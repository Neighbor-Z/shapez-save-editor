import json
import lzstring
import hashlib
import zlib

SALT = "Ec'])@^+*9zMevK3uMV4432x9%iK'="
COMPRESSION_PREFIX = "\x01"
CRC_PREFIX = "crc32".ljust(32, "-")
CHARMAP = "!#%&'()*+,-./:;<=>?@[]^_`{|}~¥¦§¨©ª«¬\xad®¯°±²³´µ¶·¸¹º»¼½¾¿ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖ×ØÙÚÛÜÝÞßàáâãäåæçèéêëìíîïðñòóôõö÷øùúûüýþÿABCDEFGHIJKLMNOPQRSTUVWXYZ"

def compress_int(i):
    i += 1
    if i == 0: return CHARMAP[0]
    res = ""
    while True:
        res += CHARMAP[i % len(CHARMAP)]
        i = i // len(CHARMAP)
        if i <= 0: break
    return res

def decompress_int(s):
    s = str(s)
    res = 0
    for i in range(len(s) - 1, -1, -1):
        res = res * len(CHARMAP) + CHARMAP.index(s[i])
    res -= 1
    return res

def decompress_object_internal(obj, keys, values):
    if isinstance(obj, list):
        return [decompress_object_internal(i, keys, values) for i in obj]
    elif isinstance(obj, dict):
        res = {}
        for k, v in obj.items():
            real_index = decompress_int(k)
            res[keys[real_index]] = decompress_object_internal(v, keys, values)
        return res
    elif isinstance(obj, str):
        real_index = decompress_int(obj)
        return values[real_index]
    return obj

def decompress_object(obj):
    if isinstance(obj, dict) and "keys" in obj and "values" in obj and "data" in obj:
        return decompress_object_internal(obj["data"], obj["keys"], obj["values"])
    return obj

def compress_object_internal(obj, keys, values, keys_map, values_map):
    if isinstance(obj, list):
        return [compress_object_internal(i, keys, values, keys_map, values_map) for i in obj]
    elif isinstance(obj, dict):
        res = {}
        for k, v in obj.items():
            if k not in keys_map:
                keys_map[k] = len(keys)
                keys.append(k)
            index = keys_map[k]
            res[compress_int(index)] = compress_object_internal(v, keys, values, keys_map, values_map)
        return res
    elif isinstance(obj, str):
        if obj not in values_map:
            values_map[obj] = len(values)
            values.append(obj)
        index = values_map[obj]
        return compress_int(index)
    return obj

def compress_object(obj):
    keys = []
    values = []
    keys_map = {}
    values_map = {}
    data = compress_object_internal(obj, keys, values, keys_map, values_map)
    return {
        "keys": keys,
        "values": values,
        "data": data
    }

def compute_crc(s):
    crc = zlib.crc32(s.encode('utf-8')) & 0xFFFFFFFF
    return CRC_PREFIX + f"{crc:08x}"

def compute_sha1(s):
    return hashlib.sha1(s.encode('utf-8')).hexdigest()

def decode_savegame(raw_data):
    if not raw_data.startswith(COMPRESSION_PREFIX):
        return json.loads(raw_data)

    lz_str = raw_data[len(COMPRESSION_PREFIX):]
    lz_str = lz_str.replace(" ", "+")
    x = lzstring.LZString()
    decompressed = x.decompressFromEncodedURIComponent(lz_str)
    
    if not decompressed:
        raise Exception("decompression failed")
        
    if len(decompressed) < 40:
        raise Exception("payload too small")

    checksum = decompressed[:40]
    json_string = decompressed[40:]
    
    if checksum.startswith(CRC_PREFIX):
        desired_checksum = compute_crc(json_string + SALT)
    else:
        desired_checksum = compute_sha1(json_string + SALT)
        
    if checksum != desired_checksum:
        raise Exception("checksum mismatch")
        
    parsed = json.loads(json_string)
    return decompress_object(parsed)

def encode_savegame(obj):
    compressed_obj = compress_object(obj)
    json_string = json.dumps(compressed_obj, separators=(',', ':'))
    checksum = compute_crc(json_string + SALT)
    
    payload = checksum + json_string
    x = lzstring.LZString()
    lz_str = x.compressToEncodedURIComponent(payload)
    return COMPRESSION_PREFIX + lz_str
