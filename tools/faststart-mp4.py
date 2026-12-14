# MP4의 moov(재생 정보)를 mdat(영상 데이터) 앞으로 옮겨, 브라우저가 파일 앞부분만 받고 바로 재생하게 한다.
# 사용: python -I tools/faststart-mp4.py 입력.mp4 출력.mp4
import struct
import sys


def boxes(data, start, end):
    while start + 8 <= end:
        size, kind = struct.unpack_from('>I4s', data, start)
        header = 8
        if size == 1:
            size = struct.unpack_from('>Q', data, start + 8)[0]
            header = 16
        elif size == 0:
            size = end - start
        yield start, size, kind, header
        start += size


def shift_offsets(moov, delta):
    def walk(start, end):
        for at, size, kind, header in boxes(moov, start, end):
            if kind in (b'trak', b'mdia', b'minf', b'stbl'):
                walk(at + header, at + size)
            elif kind in (b'stco', b'co64'):
                count = struct.unpack_from('>I', moov, at + header + 4)[0]
                wide = kind == b'co64'
                step, fmt = (8, '>Q') if wide else (4, '>I')
                for i in range(count):
                    pos = at + header + 8 + i * step
                    value = struct.unpack_from(fmt, moov, pos)[0] + delta
                    assert wide or value < 2 ** 32
                    struct.pack_into(fmt, moov, pos, value)
    walk(8, len(moov))


def main(source, target):
    data = open(source, 'rb').read()
    top = list(boxes(data, 0, len(data)))
    kinds = [kind for _, _, kind, _ in top]
    assert kinds.count(b'moov') == 1 and kinds.count(b'mdat') == 1, kinds
    if kinds.index(b'moov') < kinds.index(b'mdat'):
        print('already faststart')
        return
    head = b''.join(data[at:at + size] for at, size, kind, _ in top if kind not in (b'moov', b'mdat', b'free'))
    moov_at, moov_size = next((at, size) for at, size, kind, _ in top if kind == b'moov')
    mdat_at, mdat_size = next((at, size) for at, size, kind, _ in top if kind == b'mdat')
    moov = bytearray(data[moov_at:moov_at + moov_size])
    shift_offsets(moov, len(head) + moov_size - mdat_at)
    out = head + bytes(moov) + data[mdat_at:mdat_at + mdat_size]
    assert len(out) == len(head) + moov_size + mdat_size
    open(target, 'wb').write(out)
    print(f'moov moved to front: {len(out)} bytes')


main(*sys.argv[1:3])
