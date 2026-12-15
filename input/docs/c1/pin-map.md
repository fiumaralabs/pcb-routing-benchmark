# C1 direct-interface pin map

U6/U7 are replaced by eight 1k 0201 series resistors. R61/R64/R65 and C60–C63 are removed. Q1 and R66/R67 are unchanged. U5.18, formerly OE, now reaches carrier pad 12 as GPIO5. All other carrier pad numbers are unchanged.

## Signal paths

| Signal | Host pin | Series resistor / control | Modem pin | Edge pad |
|---|---|---|---|---|
| CARRIER_I2C_SCL | U5.39 P1.11 | - | - | 31 |
| CARRIER_I2C_SDA | U5.40 P1.12 | - | - | 30 |
| CARRIER_MODEM_DEBUG_RX | - | R75 | U3.39 MODEM_DEBUG_TX | 4 |
| CARRIER_MODEM_DEBUG_TX | - | R74 | U3.38 MODEM_DEBUG_RX | 3 |
| CARRIER_SPI_CS | U5.27 P0.02 | - | - | 39 |
| CARRIER_SPI_MISO | U5.3 P1.02 | - | - | 22 |
| CARRIER_SPI_MOSI | U5.9 P1.08 | - | - | 26 |
| CARRIER_SPI_SCK | U5.4 P1.03 | - | - | 23 |
| CARRIER_UART_RX | U5.24 P0.01 | - | - | 32 |
| CARRIER_UART_TX | U5.23 P0.00 | - | - | 33 |
| FLASH_CS | U5.21 P2.10 | - | - | - |
| FLASH_MISO | U5.20 P2.09 | - | - | - |
| FLASH_MOSI | U5.19 P2.08 | - | - | - |
| FLASH_SCK | U5.17 P2.06 | - | - | - |
| GNSS_HOST_RX | U5.8 P1.07 | - | - | - |
| GNSS_HOST_TX | U5.7 P1.06 | - | - | - |
| GPIO0_AIN0 | U5.5 P1.04 | - | - | 24 |
| GPIO1_AIN1 | U5.6 P1.05 | - | - | 25 |
| GPIO2 | U5.29 P0.04 | - | - | 40 |
| GPIO3 | U5.13 P2.02 | - | - | 36 |
| GPIO4 | U5.14 P2.03 | - | - | 35 |
| HOST_DCC | U5.46 DCC | - | - | - |
| HOST_DECA | U5.33 DECRF, U5.43 DECA | - | - | - |
| HOST_DECD | U5.45 DECD | - | - | - |
| HOST_MODEM_CTS | U5.42 P1.14 | R71 | U3.22 MODEM_RTS | - |
| HOST_MODEM_NETWORK | U5.12 P2.01 | R73 | U3.16 MODEM_NETWORK | - |
| GPIO5 | U5.18 P2.07 | - | - | 12 |
| HOST_MODEM_POWERKEY | U5.15 P2.04 | Q1 open-drain sink | U3.7 POWERKEY | - |
| HOST_MODEM_RESET | U5.16 P2.05 | Q1 open-drain sink | U3.15 nRESET | - |
| HOST_MODEM_RTS | U5.41 P1.13 | R70 | U3.23 MODEM_CTS | - |
| HOST_MODEM_RX | U5.38 P1.10 | R69 | U3.18 MODEM_TX | - |
| HOST_MODEM_STATUS | U5.11 P2.00 | R72 | U3.25 MODEM_STATUS | - |
| HOST_MODEM_TX | U5.37 P1.09 | R68 | U3.17 MODEM_RX | - |
| HOST_RESET_IC | U5.30 nRESET | - | - | - |
| HOST_RF | U5.31 ANT | - | - | - |
| HOST_SWDCLK | U5.26 SWDCLK | - | - | 38 |
| HOST_SWDIO | U5.25 SWDIO | - | - | 37 |
| HOST_XC1 | U5.34 XC1 | - | - | - |
| HOST_XC2 | U5.35 XC2 | - | - | - |
| HOST_XL1 | U5.1 P1.00 | - | - | - |
| HOST_XL2 | U5.2 P1.01 | - | - | - |
| HOST_nRESET | U5.30 nRESET via R33 | - | - | 42 |
| MODEM_USB_DN | - | - | U3.60 | 47 |
| MODEM_USB_DP | - | - | U3.59 | 46 |
| MODEM_USB_VBUS | - | - | U3.61 | 48 |
| SIM1_CLK | - | - | U3.13 via R21 | 19 |
| SIM1_DET_N | U5.28 P0.03 | - | - | 16 |
| SIM1_IO | - | - | U3.11 via R23 | 17 |
| SIM1_RST | - | - | U3.12 via R22 | 18 |
| SIM1_VOUT | - | - | U3.14 | 20 |
| SIM2_CLK | - | - | U3.62 via R24 | 51 |
| SIM2_DET | - | - | U3.79 | 50 |
| SIM2_IO | - | - | U3.64 via R26 | 53 |
| SIM2_RST | - | - | U3.63 via R25 | 52 |
| SIM2_VOUT | - | - | U3.65 | 54 |

## Peripheral constraints

- Modem UART moves from the invalid P2 UARTE00 allocation to UARTE20 on P1.09/P1.10/P1.13/P1.14. TX/RX/RTS/CTS remain host-relative and retain the correct modem-side directions. UARTE20 has a 1 Mbit/s instance ceiling; start at 115,200 bit/s and verify baud error before increasing it.
- Flash moves from SPIM20 to SPIM00: SCK P2.06, MOSI P2.08, MISO P2.09, CS P2.10. These are the dedicated group-2 pins in Table 79. At 32 MHz, configure E0/E1 extra-high drive. Keep TRACE/SWO disabled on the reused P2 pins. This is four-wire SPI; quad transfers remain unimplemented.
- GNSS stays on UARTE21, P1.06/P1.07. Carrier UART stays on UARTE30, P0.00/P0.01.
- Carrier SPI stays on SPIM22, now P1.03 SCK, P1.08 MOSI, P1.02 MISO; P0.02 remains software CS. TWIM22 uses P1.11 SCL and P1.12 SDA. SPI and I2C still share instance 22 and must be serialized.
- No cross-domain P2 connections are used by UARTE20/21 or SPIM20/21. Constant-latency mode is therefore not required for this pin allocation.
- Clock-capable pins are used for all clocks. AIN0/AIN1 stay on P1.04/P1.05. Disable NFC before using P1.02/P1.03. XL1/XL2, XC1/XC2, SWDIO/SWDCLK, nRESET, ANT and regulator pins are unchanged.
- No hardware Ioff isolation remains. Firmware must configure every modem-facing host pin as a disconnected input before modem power-off and until LDO_OUT is valid. The carrier debug transmitter must obey the same rule. The 1k resistors limit fault current; they do not prevent back-powering.
- DTR and RI, U3.19/U3.20, were not buffered in C1 and remain NC. All eight previously buffered lines receive series resistors. Nordic confirmation is pending in DevZone 365058.
- Firmware pin definitions are not implemented by this PCB change. Update board-specific firmware to this table before running on C1. Crystal load-capacitance and startup qualification remain required.

Source: owner-local Nordic nRF54L15 datasheet 4503_018 v1.0, §§8.20, 8.25 and 10.1, Tables 76, 77 and 79. Reference layout: nRF54L15-QFAA 0.8 config1.

## Edge contacts

Pin 1 remains the upper-left contact. Numbering proceeds counter-clockwise: 1–14 left, 15–28 bottom, 29–42 right, 43–56 top. The 1.27 mm pitch, holes and outline are unchanged. SIM1 stays grouped on the bottom; SIM2 and USB move to the top near their modem escape ring. VIN 6/7 faces the modem supply bank. Host debug/UART move to the right. No run exceeds six non-GND contacts; every corner has GND.

| Pad | Signal | Previous pad for this signal |
|---|---|---|
| 1 | GND | 1, 12, 15, 21, 27, 28, 29, 33, 37, 38, 39, 4, 40, 41, 42, 47, 53, 9 |
| 2 | NC | - |
| 3 | CARRIER_MODEM_DEBUG_TX | 54 |
| 4 | CARRIER_MODEM_DEBUG_RX | 55 |
| 5 | GND | 1, 12, 15, 21, 27, 28, 29, 33, 37, 38, 39, 4, 40, 41, 42, 47, 53, 9 |
| 6 | VIN | 2, 3 |
| 7 | VIN | 2, 3 |
| 8 | GND | 1, 12, 15, 21, 27, 28, 29, 33, 37, 38, 39, 4, 40, 41, 42, 47, 53, 9 |
| 9 | NC | - |
| 10 | NC | - |
| 11 | GND | 1, 12, 15, 21, 27, 28, 29, 33, 37, 38, 39, 4, 40, 41, 42, 47, 53, 9 |
| 12 | GPIO5 | - |
| 13 | VDD_HOST_1V8 | 5 |
| 14 | GND | 1, 12, 15, 21, 27, 28, 29, 33, 37, 38, 39, 4, 40, 41, 42, 47, 53, 9 |
| 15 | GND | 1, 12, 15, 21, 27, 28, 29, 33, 37, 38, 39, 4, 40, 41, 42, 47, 53, 9 |
| 16 | SIM1_DET_N | 20 |
| 17 | SIM1_IO | 19 |
| 18 | SIM1_RST | 18 |
| 19 | SIM1_CLK | 17 |
| 20 | SIM1_VOUT | 16 |
| 21 | GND | 1, 12, 15, 21, 27, 28, 29, 33, 37, 38, 39, 4, 40, 41, 42, 47, 53, 9 |
| 22 | CARRIER_SPI_MISO | 45 |
| 23 | CARRIER_SPI_SCK | 43 |
| 24 | GPIO0_AIN0 | 48 |
| 25 | GPIO1_AIN1 | 49 |
| 26 | CARRIER_SPI_MOSI | 44 |
| 27 | GND | 1, 12, 15, 21, 27, 28, 29, 33, 37, 38, 39, 4, 40, 41, 42, 47, 53, 9 |
| 28 | GND | 1, 12, 15, 21, 27, 28, 29, 33, 37, 38, 39, 4, 40, 41, 42, 47, 53, 9 |
| 29 | GND | 1, 12, 15, 21, 27, 28, 29, 33, 37, 38, 39, 4, 40, 41, 42, 47, 53, 9 |
| 30 | CARRIER_I2C_SDA | 14 |
| 31 | CARRIER_I2C_SCL | 13 |
| 32 | CARRIER_UART_RX | 11 |
| 33 | CARRIER_UART_TX | 10 |
| 34 | GND | 1, 12, 15, 21, 27, 28, 29, 33, 37, 38, 39, 4, 40, 41, 42, 47, 53, 9 |
| 35 | GPIO4 | 52 |
| 36 | GPIO3 | 51 |
| 37 | HOST_SWDIO | 7 |
| 38 | HOST_SWDCLK | 8 |
| 39 | CARRIER_SPI_CS | 46 |
| 40 | GPIO2 | 50 |
| 41 | GND | 1, 12, 15, 21, 27, 28, 29, 33, 37, 38, 39, 4, 40, 41, 42, 47, 53, 9 |
| 42 | HOST_nRESET | 6 |
| 43 | GND | 1, 12, 15, 21, 27, 28, 29, 33, 37, 38, 39, 4, 40, 41, 42, 47, 53, 9 |
| 44 | GND | 1, 12, 15, 21, 27, 28, 29, 33, 37, 38, 39, 4, 40, 41, 42, 47, 53, 9 |
| 45 | GND | 1, 12, 15, 21, 27, 28, 29, 33, 37, 38, 39, 4, 40, 41, 42, 47, 53, 9 |
| 46 | MODEM_USB_DP | 30 |
| 47 | MODEM_USB_DN | 31 |
| 48 | MODEM_USB_VBUS | 32 |
| 49 | GND | 1, 12, 15, 21, 27, 28, 29, 33, 37, 38, 39, 4, 40, 41, 42, 47, 53, 9 |
| 50 | SIM2_DET | 26 |
| 51 | SIM2_CLK | 23 |
| 52 | SIM2_RST | 24 |
| 53 | SIM2_IO | 25 |
| 54 | SIM2_VOUT | 22 |
| 55 | GND | 1, 12, 15, 21, 27, 28, 29, 33, 37, 38, 39, 4, 40, 41, 42, 47, 53, 9 |
| 56 | GND | 1, 12, 15, 21, 27, 28, 29, 33, 37, 38, 39, 4, 40, 41, 42, 47, 53, 9 |

The six bottom thermal lands reuse GND numbers 1, 5, 8, 11, 14 and 15 at their original coordinates. They are separate physical lands, not extra signals.

## No-buffer connectivity delta

Removed U6/U7, C60–C63 and R61/R64/R65: nine parts. Added R68–R75: eight parts. Total: 79 → 78 BOM entries, including copper J20; net delta −1. Fitted counts are 65 base, 71 with GNSS, 72 with BLE, or 78 with both.

Each resistor pin 1 takes the former buffer's host/carrier net; pin 2 takes its modem net. There are no signal pull-ups to either rail. MODEM_IO_1V8 now supplies only its existing modem bypass capacitor. GPIO5 joins U5.18 and J20.12. All Q1 pins, gate pulldowns, host peripheral assignments, SIM paths, and RF paths are unchanged. [The checked netlist delta](../../hardware/c1/review/nobuf-netlist-changes.json) records every changed pin.
