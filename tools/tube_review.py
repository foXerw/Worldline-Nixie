"""Offline review of professional IN-14 characterization records. No hardware I/O."""
import argparse
import csv
from dataclasses import dataclass
from decimal import Decimal as D, InvalidOperation
from pathlib import Path

FIELDS='sample lot role electrode pin condition v_min v_max v_err i_min_ma i_max_ma i_err_ma switch_max_v leak_total_ua strike_ok ghost_free evidence'.split()
ROLES={'digit':(D('2.5'),D('3'),D('2.75')),
       'point':(D('.3'),D('.7'),D('.50'))}
PINS={'digit':{f'K{i}':i+2 if i else 12 for i in range(10)},'point':{'PL':2}}
CONDITIONS=('cold_dark','warm')
BUS_LOW,BUS_HIGH=D(200),D(210)
TOL=D('.01')


def template(path):
    with path.open('x',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS,lineterminator='\n')
        w.writeheader()
        for role,pins in PINS.items():
            for key,pin in pins.items():
                for condition in CONDITIONS:
                    w.writerow(dict(role=role,electrode=key,pin=pin,condition=condition))


@dataclass(frozen=True)
class Limits:
    r_low: D
    r_high: D
    headroom: D
    loss: D
    allowed_error: D
    current_ok: bool
    optical_ok: bool


def evaluate(row):
    if set(row)!=set(FIELDS) or any(not v or not v.strip() for v in row.values()):
        raise ValueError('missing or extra field')
    role=row['role']
    key=row['electrode']
    if (role not in ROLES or key not in PINS[role] or str(PINS[role][key])!=row['pin']
            or row['condition'] not in CONDITIONS):
        raise ValueError('wrong role, electrode, pin or condition')
    if any(row[k] not in ('yes','no') for k in ('strike_ok','ghost_free')):
        raise ValueError('use yes or no for optical checks')
    try:
        values=[D(row[k]) for k in FIELDS[6:14]]
    except InvalidOperation as exc:
        raise ValueError('invalid decimal value') from exc
    if any(not x.is_finite() or not 0<=x<=10000 for x in values):
        raise ValueError('non-finite, negative or implausible value')
    a,b,dv,c,d,di,drop,leak=values
    if a>b or a<=dv or c>d or c<di:
        raise ValueError('reversed interval or invalid uncertainty')
    floor,ceiling,target=ROLES[role]
    lo,hi=a-dv,b+dv
    # Unselected cathode current can divert part of the common anode current.
    diverted=leak/1000
    r_low=(BUS_HIGH-lo)/(ceiling*(1-TOL))
    r_high=(BUS_LOW-hi-drop)/((floor+diverted)*(1+TOL))
    return Limits(r_low,r_high,BUS_LOW-hi-drop,
                  max(D(0),BUS_HIGH-lo)*ceiling/1000,
                  min(ceiling-target,target-floor-diverted),
                  floor<=c-di and d+di<=ceiling,
                  row['strike_ok']=='yes' and row['ghost_free']=='yes')


def review(path):
    groups={}
    with path.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        if reader.fieldnames!=FIELDS:
            raise ValueError('unexpected CSV header')
        for line,row in enumerate(reader,2):
            try:
                result=evaluate(row)
            except ValueError as e:
                raise ValueError(f'row {line}: {e}') from e
            group=(row['lot'],row['sample'],row['role'])
            key=(row['electrode'],row['condition'])
            records=groups.setdefault(group,{})
            if key in records:
                raise ValueError(f'row {line}: duplicate record')
            records[key]=result
    if not groups:
        raise ValueError('empty input')
    for group,records in groups.items():
        required={(e,c) for e in PINS[group[2]] for c in CONDITIONS}
        if set(records)!=required:
            raise ValueError(f'{group}: missing {sorted(required-set(records))}')
    return groups


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('file',type=Path)
    ap.add_argument('--template',action='store_true')
    args=ap.parse_args()
    if args.template:
        template(args.file)
        return
    try:
        groups=review(args.file)
    except (ValueError,OSError) as exc:
        ap.error(str(exc))
    flagged=False
    print('STUDY ONLY | 200..210 V scenario | no build or safety approval')
    for ident,rows in groups.items():
        values=list(rows.values())
        lower=max(x.r_low for x in values)
        upper=min(x.r_high for x in values)
        head=min(x.headroom for x in values)
        error=min(x.allowed_error for x in values)
        print('/'.join(ident),f'R interval (kOhm) {lower:.4f} .. {upper:.4f}',
              'EMPTY' if lower>upper or upper<=0 else 'nonempty')
        print(f'  active stage headroom <= {head:.3f} V; series loss bound '
              f'{max(x.loss for x in values):.5f} W; error budget {error:.4f} mA')
        for key,x in rows.items():
            if not x.current_ok or not x.optical_ok or x.headroom<=0 or x.allowed_error<=0:
                print('  HOLD',*key,x)
                flagged=True
    if flagged:
        raise SystemExit(1)


if __name__=='__main__':
    main()
