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

#Decoding one packet. Takes 47 raw bytes that passed CRC and turns them into real values#
#Values: Rotation speed and List of angle, distance, intensity for each 12 measurements
#<little endian format,  H= unsigned 2 byte number 0->65535, B= unsigned single byte number 0->255
def parse_packet(pkt):
    speed, start = struct.unpack_from("<HH",pkt,2) 
    end, timestamp = struct.unpack_from("<HH",pkt, 6 + POINTS_PER_PACK * 3)

    #Angles are sent in hundreds of a degree 19439=194.39 degrees
    start_deg= start/100.0
    end_deg = end/100.0

    #Angle correctin if packet crosses 0 degrees
    if end_deg < start_deg:
        end_deg += 360.0

    #Breaking out the 12 points from first and last angle
    step = (end_deg - start_deg)/(POINTS_PER_PACK)
    points = []
    for i in range(POINTS_PER_PACK):
        dist, intensity = struct.unpack_from("<HB",pkt, 6+i*3)
        angle = (start_deg + step *i)%360.0

        points.append((angle, dist, intensity))
    return speed, points
    
   
