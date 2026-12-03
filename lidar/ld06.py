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

#CRC checksum precalculated for 256 entry instead of calculating bit by bit as its more efficient
def _make_crc_table(poly=0x4D):
    table =[]
    for i in range(256): #one entry per byte value
        crc =i
        for _ in range(8): #process 8 bits of byte
            if crc & 0x80:
                crc = ((crc << 1)^poly) & 0xFF
            else:
                crc = (crc << 1) & 0xFF
        table.append(crc)
    return table

CRC_TABLE = _make_crc_table() #CRC table built on start up.

#return the sequence of bytes using the lookup table
def crc8(data):
    crc=0
    for b in data:
        crc = CRC_TABLE[(crc ^ b) & 0xFF]
    return crc