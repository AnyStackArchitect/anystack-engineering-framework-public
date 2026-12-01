"""Example CLI: integer GiB capacity estimate, not a real backup sizing engine."""
import argparse

def positive(value):
    try: n=int(value)
    except ValueError as e: raise argparse.ArgumentTypeError('positive integer required') from e
    if n < 1: raise argparse.ArgumentTypeError('positive integer required')
    return n

def capacity(daily_gib, days, copies=1):
    if not isinstance(copies,int) or isinstance(copies,bool) or copies < 1:
        raise ValueError("copies must be a positive integer")
    return daily_gib * days * copies

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('daily_gib',type=positive);parser.add_argument('days',type=positive)
    parser.add_argument('--copies',type=positive,default=1)
    a=parser.parse_args();print(f'{capacity(a.daily_gib,a.days,a.copies)} GiB')

if __name__=='__main__':main()
