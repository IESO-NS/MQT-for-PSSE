def calculate_slg_fault_impedance(Z1, Z2, Z0):
    return Z1 + Z2 + Z0

def calculate_2ph_fault_impedance(Z1, Z2):
    return Z1 + Z2

def calculate_2phg_fault_impedance(Z1, Z2, Z0):
    numerator = Z0 * Z2 * (Z1 + Z2)
    denominator = (Z0 * Z2) + (Z0 * Z1) + (2 * Z1 * Z2)
    Zf = numerator / denominator
    return Zf




# Example usage with complex impedances:
Z1 = complex(0.014309,0.178417)  # positive sequence impedance (p.u.)
Z2 = complex(0.025951,0.217572)  # negative sequence impedance (p.u.)
Z0 = complex(0.001410,0.077884)  # zero sequence impedance (p.u.)

Z1 = complex(0.014314,0.178433)  # positive sequence impedance (p.u.)
Z2 = complex(0.025970,0.217619)  # negative sequence impedance (p.u.)
Z0 = complex(0.001410,0.077886)  # zero sequence impedance (p.u.)

Z_fault = calculate_2ph_fault_impedance(Z1, Z2)
Y_fault = 1/Z_fault
print(f"2PH (LL) fault impedance: {Z_fault}")
print(f"2PH (LL) fault admittance: {Y_fault}")

Z_fault = calculate_2phg_fault_impedance(Z1, Z2, Z0)
Y_fault = 1/Z_fault
print(f"2PHG fault impedance: {Z_fault}")
print(f"2PHG fault admittance: {Y_fault}")

Z_fault = calculate_slg_fault_impedance(Z1, Z2, Z0)
Y_fault = 1/Z_fault
print(f"SLG fault impedance: {Z_fault}")
print(f"SLG fault admittance: {Y_fault}")
