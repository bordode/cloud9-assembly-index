"""Toy arithmetic for Fell gravitational-engine note. Not GR simulation."""
C = 299_792_458.0

def photon_thrust(power_w): return power_w / C
def engine_thrust(power_w, efficiency=0.923): return efficiency * photon_thrust(power_w)
def power_for_thrust(thrust_n, efficiency=0.923): return thrust_n * C / efficiency
def asymmetry(up, down): return (up-down)/(up+down) if up+down else 0.0

if __name__ == "__main__":
    for gw in (1, 1000):
        print(gw, "GW photon N", photon_thrust(gw*1e9), "engine 92.3% N", engine_thrust(gw*1e9))
    print("power W for 9810 N (1g on 1000kg) at 92.3%:", power_for_thrust(9810))
    print("quadrupole ceiling 66.7%, next 82.7%, 16-pair reported 92.3%")
