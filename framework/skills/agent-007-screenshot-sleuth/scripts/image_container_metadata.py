"""Bounded image-container inventory; no metadata is removed or exported raw.

Coverage is container metadata only, not hidden pixel messages, C2PA signature
validation, copyright ownership, or decompression/decoder exploit detection.
"""
from __future__ import annotations
import re, struct, zlib
from pathlib import Path

MAX_IMAGE=128*1024*1024
MAX_RECORD=12*1024*1024
MAX_DECODED=1024*1024
MAX_RECORDS=10000
PNG_SIG=b'\x89PNG\r\n\x1a\n'
class ContainerError(ValueError): pass

def _inflate(data):
    try:
        decoder=zlib.decompressobj(); out=decoder.decompress(data,MAX_DECODED+1)
        if len(out)>MAX_DECODED or decoder.unconsumed_tail or not decoder.eof:
            raise ContainerError('COMPRESSED_METADATA_LIMIT_OR_TRUNCATION')
        if decoder.unused_data: raise ContainerError('COMPRESSED_METADATA_TRAILER')
        return out
    except zlib.error as exc: raise ContainerError('INVALID_COMPRESSED_METADATA') from exc

def _text(kind,data):
    try:
        if kind==b'zTXt':
            key,rest=data.split(b'\0',1)
            if not rest or rest[0]!=0: raise ContainerError('INVALID_ZTXT_METHOD')
            return key+b' '+_inflate(rest[1:])
        if kind==b'iTXt':
            key,rest=data.split(b'\0',1)
            if len(rest)<2 or rest[0] not in (0,1) or rest[1]!=0: raise ContainerError('INVALID_ITXT_FLAGS')
            compressed=rest[0]; language,translated,text=rest[2:].split(b'\0',2)
            return key+b' '+language+b' '+translated+b' '+(_inflate(text) if compressed else text)
        if kind==b'iCCP':
            key,rest=data.split(b'\0',1)
            if not rest or rest[0]!=0:raise ContainerError('INVALID_ICCP_METHOD')
            return key+b' '+_inflate(rest[1:])
        return data
    except (ValueError,IndexError) as exc: raise ContainerError('MALFORMED_TEXT_METADATA') from exc

def _flags(kind,data,where):
    lower=data.lower()
    provenance=kind in (b'caBX',b'c2pa',b'jumb',b'C2PA') or b'c2pa' in lower or b'jumbf' in lower
    if provenance:
        yield ('image-provenance-container','MEDIUM',where)
    elif any(x in lower for x in (b'openai',b'chatgpt',b'content credentials',b'contentcredentials')):
        yield ('image-ai-provenance','MEDIUM',where)
    elif kind in (b'tEXt',b'zTXt',b'iTXt'):
        yield ('image-text-metadata','MEDIUM',where)
    else:
        yield ('image-container-metadata','MEDIUM',where)
    if b'gpslatitude' in lower or b'gpslongitude' in lower:
        yield ('image-metadata-gps','HIGH',where)
    if re.search(rb'(?:api[_-]?key|password|secret|access[_-]?token)\s*[:=]\s*[^\s<]{8,}',lower):
        yield ('image-sensitive-metadata','HIGH',where)

def records(path:Path):
    size=path.stat().st_size
    if size>MAX_IMAGE: raise ContainerError('IMAGE_CONTAINER_EXCEEDS_128MIB')
    with path.open('rb') as f:
        head=f.read(12)
        if head.startswith(PNG_SIG):yield from _png(f,size)
        elif head[:2]==b'\xff\xd8':yield from _jpeg(f,size)
        elif head[:4]==b'RIFF' and head[8:12]==b'WEBP':yield from _webp(f,size)
        else: yield ('image-container-coverage-unsupported','REVIEW','Container inventory unsupported; separate format inspection required')

def _png(f,length):
    at=8;count=0;end=False
    metadata={b'tEXt',b'zTXt',b'iTXt',b'eXIf',b'iCCP',b'caBX',b'c2pa',b'jumb'}
    known={b'IHDR',b'PLTE',b'IDAT',b'IEND',b'tRNS',b'gAMA',b'cHRM',b'sRGB',b'sBIT',b'bKGD',b'pHYs',b'hIST',b'sPLT',b'tIME',b'acTL',b'fcTL',b'fdAT',b'cICP',b'mDCV',b'cLLI'}
    while at+12<=length:
        if count>=MAX_RECORDS:raise ContainerError('PNG_TOO_MANY_CHUNKS')
        f.seek(at);head=f.read(8);size=struct.unpack('>I',head[:4])[0];kind=head[4:]
        if not re.fullmatch(rb'[A-Za-z]{4}',kind):raise ContainerError('INVALID_PNG_CHUNK_NAME')
        if at+12+size>length:raise ContainerError('PNG_TRUNCATED_CHUNK')
        collect=kind in metadata or kind not in known
        if collect and size>MAX_RECORD:raise ContainerError('PNG_OVERSIZED_METADATA')
        crc=zlib.crc32(kind);remaining=size;parts=[]
        while remaining:
            block=f.read(min(65536,remaining))
            if not block:raise ContainerError('PNG_TRUNCATED_PAYLOAD')
            crc=zlib.crc32(block,crc);remaining-=len(block)
            if collect:parts.append(block)
        if (crc&0xffffffff)!=struct.unpack('>I',f.read(4))[0]:raise ContainerError('PNG_CRC_MISMATCH')
        where='PNG '+kind.decode('ascii')+' chunk at offset '+str(at)
        if collect:
            data=b''.join(parts)
            if kind not in metadata:
                yield ('image-container-coverage-unknown','REVIEW',where)
            else:
                yield from _flags(kind,_text(kind,data),where)
        if kind==b'IEND':
            if size:raise ContainerError('INVALID_IEND_LENGTH')
            end=True;at+=12
            if at<length:yield ('image-container-trailing-data','REVIEW','PNG data after IEND at offset '+str(at))
            break
        at+=12+size;count+=1
    if not end:raise ContainerError('PNG_MISSING_IEND')

def _jpeg(f,length):
    # JPEG scan data may contain stuffed FF00, restart markers, and multiple scans.
    f.seek(0);data=f.read(MAX_IMAGE+1);at=2;count=0;scan=False;end=False
    while at<len(data):
        if count>=MAX_RECORDS:raise ContainerError('JPEG_TOO_MANY_SEGMENTS')
        if scan:
            at=data.find(b'\xff',at)
            if at<0:break
        start=at
        if data[at]!=255:raise ContainerError('JPEG_MARKER_CORRUPT')
        while at<len(data) and data[at]==255:at+=1
        if at>=len(data):break
        m=data[at];at+=1
        if scan and (m==0 or 0xd0<=m<=0xd7):continue
        scan=False;count+=1
        if m==0xd9:
            end=True
            if at<len(data):yield ('image-container-trailing-data','REVIEW','JPEG data after EOI at offset '+str(at))
            break
        if m==1 or 0xd0<=m<=0xd7:continue
        if at+2>len(data):raise ContainerError('JPEG_TRUNCATED_SEGMENT')
        size=struct.unpack('>H',data[at:at+2])[0]
        if size<2 or at+size>len(data):raise ContainerError('JPEG_INVALID_SEGMENT_LENGTH')
        payload=data[at+2:at+size];at+=size
        if 0xe0<=m<=0xef or m==0xfe:
            where=('JPEG APP'+str(m-0xe0) if m!=0xfe else 'JPEG COM')+' segment at offset '+str(start)
            if m==0xe0 and payload.startswith((b'JFIF\0',b'JFXX\0')):pass
            elif m==0xee and payload.startswith(b'Adobe'):pass
            elif m in (0xe1,0xe2,0xed,0xfe) or b'c2pa' in payload.lower() or m==0xeb:
                yield from _flags(b'c2pa' if m==0xeb else b'JPEG',payload,where)
            else:yield ('image-container-coverage-unknown','REVIEW',where)
        if m==0xda:scan=True
    if not end:raise ContainerError('JPEG_MISSING_EOI')

def _webp(f,length):
    f.seek(4);size=struct.unpack('<I',f.read(4))[0];boundary=size+8
    if boundary>length or boundary<12:raise ContainerError('WEBP_RIFF_SIZE_MISMATCH')
    at=12;count=0
    while at+8<=boundary:
        if count>=MAX_RECORDS:raise ContainerError('WEBP_TOO_MANY_CHUNKS')
        f.seek(at);head=f.read(8);kind=head[:4];size=struct.unpack('<I',head[4:])[0]
        after=at+8+size+(size&1)
        if after>boundary:raise ContainerError('WEBP_CHUNK_SIZE_INVALID')
        where='WebP '+kind.decode('ascii','replace').strip()+' chunk at offset '+str(at)
        if kind in (b'EXIF',b'XMP ',b'ICCP',b'C2PA'):
            if size>MAX_RECORD:raise ContainerError('WEBP_OVERSIZED_METADATA')
            yield from _flags(kind,f.read(size),where)
        elif kind not in (b'VP8 ',b'VP8L',b'VP8X',b'ALPH',b'ANIM',b'ANMF'):
            yield ('image-container-coverage-unknown','REVIEW',where)
        # Animated frame payloads contain nested RIFF-like records not decoded here.
        elif kind==b'ANMF':yield ('image-container-coverage-nested','REVIEW',where)
        at=after;count+=1
    if at!=boundary:raise ContainerError('WEBP_TRUNCATED_CHUNK_HEADER')
    if boundary<length:yield ('image-container-trailing-data','REVIEW','WebP data after RIFF at offset '+str(boundary))
