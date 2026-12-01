"""Example CLI: integer GiB capacity estimate, not a real backup sizing engine."""
import argparse

def positive(value):
    try: n=int(value)
    except ValueError as e: raise argparse.ArgumentTypeError('positive integer required') from e
    if n < 1: raise argparse.ArgumentTypeError('positive integer required')
    return n

def capacity(daily_gib, days):
    return daily_gib * days

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('daily_gib',type=positive);parser.add_argument('days',type=positive)
    a=parser.parse_args();print(f'{capacity(a.daily_gib,a.days)} GiB')

if __name__=='__main__':main()
