#File reads packets from LD06 on UART5, checks each packets CRC and prints its distance in four directions
#imports for cl options, and port options
import argparse
import struct
import time
import serial 

#Fixed values from LD06 datasheet
PORT ="/dev/ttyAMA5"
BAUD= 230400

HEADER = 0X54
VER_LEN = 0X2C
POINTS_PER_PACK = 12
PACKET_LEN = 47

#CRC checksum