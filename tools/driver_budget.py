"""Screen DC limits, never infer a build value or touch-safe state from this model."""
from dataclasses import dataclass
import math

@dataclass(frozen=True)
class Envelope:
    vmin: float
    vmax: float
    imin_ma: float
    imax_ma: float

    def resistor_window_kohm(self, bus_min, bus_max, tolerance):
        if not (0 <= self.vmin <= self.vmax < bus_min <= bus_max and
                0 < self.imin_ma <= self.imax_ma and 0 <= tolerance < 1):
            raise ValueError('invalid or non-conducting DC envelope')
        # V / mA = kOhm. Ignore the switch drop and treat tube voltage as bounded.
        lo=(bus_max-self.vmin)/(self.imax_ma*(1-tolerance))
        hi=(bus_min-self.vmax)/(self.imin_ma*(1+tolerance))
        return lo,hi

DIGIT=Envelope(128,170,2.5,3.0)
POINT_MA=(.3,.7)  # Unknown maintaining voltage; no resistor calculation.

def screen(bus_min,bus_max,tol):
    lo,hi=DIGIT.resistor_window_kohm(bus_min,bus_max,tol)
    low=7*DIGIT.imin_ma+POINT_MA[0]
    high=7*DIGIT.imax_ma+POINT_MA[1]
    return {
        'R lower bound (kOhm)':lo,
        'R upper bound (kOhm)':hi,
        'fixed R feasible under assumptions':lo<=hi,
        'load min (W)':bus_min*low/1000,
        'load max (W)':bus_max*high/1000,
        'max normal digit series loss (W)':(bus_max-DIGIT.vmin)*DIGIT.imax_ma/1000,
        'digit short, limit intact (W)':bus_max*DIGIT.imax_ma/1000,
        'point short, limit intact (W)':bus_max*POINT_MA[1]/1000,
        'stored energy per uF (mJ)':bus_max**2/2000,
    }

if __name__=='__main__':
    for vmin,vmax,tol in [(200,200,0),(200,210,.01)]:
        result=screen(vmin,vmax,tol)
        print(f'\nStudy only: {vmin}..{vmax} V, R tolerance {tol:.1%}')
        for k,v in result.items():
            print(k,round(v,4) if isinstance(v,float) else v)
        assert not result['fixed R feasible under assumptions']
    assert DIGIT.resistor_window_kohm(200,200,0)==(24,12)
    assert math.isclose(result['load max (W)'],4.557)
    assert math.isclose(result['digit short, limit intact (W)'],.63)
    assert math.isclose(result['stored energy per uF (mJ)'],22.05)
    # Optimistic copper gap even ignoring annular rings, with straight leads.
    assert 1.39-.8 < 1.2
