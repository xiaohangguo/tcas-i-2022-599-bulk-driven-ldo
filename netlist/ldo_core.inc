* TCAS-I-2022-599 Fig.3 Bulk-Driven CL-LDO (100% Real GF180MCU PDK Devices, Zero Ideal Elements)
.subckt bd_cl_ldo vin vss vref vbp vout fb_in
* --- Biasing branches (MB1-MB7) ---
* External IBIAS=1nA sinks from vbp (=ibias_ref) to vss
Xmb1 vbp vbp vin vin pfet_03v3 W=50u L=0.5u m=6

* VBN generation (MB2 mirrors into MB3)
Xmb2 vbn vbp vin vin pfet_03v3 W=50u L=0.5u m=3
Xmb3 vbn vbn vss vss nfet_03v3 W=50u L=0.5u m=1

* VCN generation (MB4 mirrors into MB5, higher VGS for NMOS cascode)
Xmb4 vcn vbp vin vin pfet_03v3 W=50u L=0.5u m=3
Xmb5 vcn vcn vss vss nfet_03v3 W=10u L=1.0u m=1

* VCP generation (MB6 diode-connected PMOS biased by MB7 NMOS)
Xmb6 vcp vcp vin vin pfet_03v3 W=20u L=0.5u m=1
Xmb7 vcp vbn vss vss nfet_03v3 W=50u L=0.5u m=1

* --- Error Amplifier Stage 1: Bulk-Driven PMOS Diff Pair + Folded Cascode ---
Xmbp vtail vbp vin vin pfet_03v3 W=50u L=0.5u m=6
Xm1b nc1 vss vtail fb_in pfet_03v3 W=50u L=0.5u m=8
Xm2b nc2 vss vtail vref  pfet_03v3 W=50u L=0.5u m=8

Xmc1 nc1 vbn vss vss nfet_03v3 W=50u L=0.5u m=2
Xmc2 nc2 vbn vss vss nfet_03v3 W=50u L=0.5u m=2
Xmc3 nc5 vcn nc1 vss nfet_03v3 W=50u L=0.5u m=2
Xmc4 vo1 vcn nc2 vss nfet_03v3 W=50u L=0.5u m=2

Xmc7 nc7 nc5 vin vin pfet_03v3 W=50u L=0.5u m=4
Xmc8 nc8 nc5 vin vin pfet_03v3 W=50u L=0.5u m=4
Xmc5 nc5 vcp nc7 vin pfet_03v3 W=50u L=0.5u m=4
Xmc6 vo1 vcp nc8 vin pfet_03v3 W=50u L=0.5u m=4

* --- Error Amplifier Stage 2: Non-Inverting Gain Stage (MS1-MS4) ---
Xms1 ns2  vo1 vin vin pfet_03v3 W=50u L=0.5u m=4
Xms2 ns2  ns2 vss vss nfet_03v3 W=50u L=0.5u m=1
Xms3 voea ns2 vss vss nfet_03v3 W=50u L=0.5u m=8
Xms4 voea vbp vin vin pfet_03v3 W=50u L=0.5u m=2

* --- Pass Branch (MP + MBout) & Real GF180MCU MIM Nested Miller Compensation ---
Xmp    vout voea vin  vin  pfet_03v3 W=50u L=0.28u m=1500
Xmbout vss  vref vout vout pfet_03v3 W=50u L=0.28u m=3500

* Real GF180MCU 2.0 fF/um^2 MIM capacitor (CC1); CC2 realized purely by intrinsic Cdg of MP
XC_cc1 vout vo1 cap_mim_2f0fF c_width=50e-6 c_length=50e-6 m=18
.ends bd_cl_ldo
