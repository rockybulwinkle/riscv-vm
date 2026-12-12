import conf
import util
import datetime

#Just a simple read/write memory to start with.
#All addresses R/W for now. May start implemention MMU or memory regions later...

#MEMORY REGIONS ARE HEREEEEE YEEEEEEEEEEEEE



LITTLE=0 #Used to be a string. Now the comparisons should be faster?
ENDIAN=LITTLE


class UnalignedException(Exception):
    pass


PSHIFT = 12
UART_PAGE = 0xA0000000 >> PSHIFT
PMASK = (1 << (PSHIFT))-1

class UART:
    def __init__(self, parent):
        self.parent = parent

    def __getitem__(self, idx):
        if conf.DEBUG: print("getch:", end="", flush=True)
        start=datetime.datetime.now()
        val = util.getch()
        end=datetime.datetime.now()
        self.parent._time_spent_waiting+= end-start
        if conf.DEBUG: print(val)
        val = ord(val)
        return val

    def __setitem__(self, idx, val):
        if conf.DEBUG:
            print("******Printed char:", chr(val&0xFF))
        else:
            print(chr(val&0xFF), end="", flush=True)

class MemoryRegion(bytearray):
    pass # :) don't need more for now

class Memory:
    def __init__(self):
        self._mem = dict()
        self._mem[UART_PAGE] = UART(self)
        self._time_spent_waiting = datetime.timedelta()


    def load_pages(self, addr, filelike):
        if addr%(1<<PSHIFT):
            #Don't worry about unaligned for now...
            raise UnalignedException()

        paddr = addr >> PSHIFT
        while True:
            pdata = filelike.read(1<<PSHIFT)
            if not len(pdata):
                break

            try:
                page = self._mem[paddr]
            except:
                page = bytearray(1 << PSHIFT)
                self._mem[paddr] = page
           
            page[:len(pdata)] = pdata
            print(page)
            paddr+=1
        
    def peek(self, addr, num_bytes):
        addr &= 0xFFFFFFFF

        if addr%num_bytes:
            raise UnalignedException()

        paddr = addr >> PSHIFT
        
        #The UART technically can only handle a num_bytes of 1.
        #I don't care. I say that if they try that, their impl is broken!
        #This way I can keep the same code path...
        
        try:
            page = self._mem[paddr]
        except KeyError:
            return 0

        addr &= PMASK
        
        val = 0
        if ENDIAN==LITTLE:
            for i in range(num_bytes):
                val |= page[i+addr] << (8*i)
        else:
            for i in range(num_bytes):
                val |= page[num_bytes-1-i+addr] << (8*i)
        if conf.DEBUG: print ("Read %d bytes at addr"%num_bytes, hex(addr), ", data=", hex(val))
        return val

    def poke(self, addr, val, num_bytes):
        addr &= 0xFFFFFFFF
        if addr%num_bytes:
            raise UnalignedException()

        paddr = addr >> PSHIFT

        try:
            page = self._mem[paddr]
        except:
            page = bytearray(1 << PSHIFT)
            self._mem[paddr] = page
        addr &= PMASK

        if ENDIAN==LITTLE:
            for i in range(num_bytes):
                page[i+addr] = (val >> (8*i)) & 0xFF
        else:
            for i in range(num_bytes):
                page[num_bytes-1-i+addr] = (val >> (8*i)) & 0xFF
        
        if conf.DEBUG: print ("Wrote %d bytes at addr"%num_bytes, hex(addr), ", data=", hex(val))
