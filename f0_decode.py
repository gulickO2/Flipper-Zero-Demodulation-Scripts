sequences = [
    "101010101010000000010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101 [Pause: 76554 samples]",
    "101010101010000000010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101 [Pause: 77212 samples]",
    "101010101010000000010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101 [Pause: 77212 samples]",
    "101010101010000000010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101 [Pause: 0 samples]"
]

def create_proper_ook_sub():
    """Create .sub file with proper OOK timing for 315MHz"""
    
    # COMMON 315MHz OOK TIMINGS (proven to work)
    # Format: [tone_duration, silence_duration] in microseconds
    
    # Try these timing sets in order:
    
    # Set 1: Most common (300/600 pattern)
    bit_0 = [400, -800]    # 400μs tone, 800μs silence
    bit_1 = [800, -400]    # 800μs tone, 400μs silence
    
    # Set 2: Alternative common pattern
    # bit_0 = [500, -1000]   # 500μs tone, 1000μs silence  
    # bit_1 = [1000, -500]   # 1000μs tone, 500μs silence
    
    # Set 3: Faster pattern
    # bit_0 = [300, -600]    # 300μs tone, 600μs silence
    # bit_1 = [600, -300]    # 600μs tone, 300μs silence

    gap = [-50000]  # 50ms silence between sequences

    raw_data = []
    
    for i, seq in enumerate(sequences):
        bits = seq.split(" [Pause: ")[0]
        
        print(f"Processing {len(bits)} bits...")
        
        # Convert each bit to tone/silence pairs
        for bit in bits:
            if bit == '1':
                raw_data.extend(bit_1)
            else:  # bit == '0'
                raw_data.extend(bit_0)
        
        # Add gap between sequences (except after last one)
        if i < len(sequences) - 1:
            raw_data.extend(gap)
    
    return raw_data

# Generate the timings
print("Generating OOK signal with common 315MHz timings...")
timings = create_proper_ook_sub()

# Create the .sub file
sub_content = f"""Filetype: Flipper SubGhz RAW File
Version: 1
Frequency: 315000000
Preset: FuriHalSubGhzPresetOok650Async
Protocol: RAW
RAW_Data: {" ".join(map(str, timings))}
"""

with open("315mhz_proper.sub", "w") as f:
    f.write(sub_content)

print("✅ Created 315mhz_proper.sub")
print(f"📊 Timing entries: {len(timings)}")
print("🔧 Using: 400μs/800μs tone pattern")
print("🎯 This should create clean ON/OFF tones the Flipper can properly detect")
    ]

def create_proper_ook_sub():
    """Create .sub file with proper OOK timing for 315MHz"""
    
    # COMMON 315MHz OOK TIMINGS (proven to work)
    # Format: [tone_duration, silence_duration] in microseconds
    
    # Try these timing sets in order:
    
    # Set 1: Most common (300/600 pattern)
    bit_0 = [400, -800]    # 400μs tone, 800μs silence
    bit_1 = [800, -400]    # 800μs tone, 400μs silence
    
    # Set 2: Alternative common pattern
    # bit_0 = [500, -1000]   # 500μs tone, 1000μs silence  
    # bit_1 = [1000, -500]   # 1000μs tone, 500μs silence
    
    # Set 3: Faster pattern
    # bit_0 = [300, -600]    # 300μs tone, 600μs silence
    # bit_1 = [600, -300]    # 600μs tone, 300μs silence
    
    gap = [-30000]  # 30ms silence between sequences
    
    raw_data = []
    
    for i, seq in enumerate(sequences):
        bits = seq.split(" [Pause: ")[0]
        
        print(f"Processing {len(bits)} bits...")
        
        # Convert each bit to tone/silence pairs
        for bit in bits:
            if bit == '1':
                raw_data.extend(bit_1)
            else:  # bit == '0'
                raw_data.extend(bit_0)
        
        # Add gap between sequences (except after last one)
        if i < len(sequences) - 1:
            raw_data.extend(gap)
    
    return raw_data

# Generate the timings
print("Generating OOK signal with common 315MHz timings...")
timings = create_proper_ook_sub()

# Create the .sub file
sub_content = f"""Filetype: Flipper SubGhz RAW File
Version: 1
Frequency: 315000000
Preset: FuriHalSubGhzPresetOok650Async
Protocol: RAW
RAW_Data: {" ".join(map(str, timings))}
"""

with open("315mhz_proper.sub", "w") as f:
    f.write(sub_content)

print("✅ Created 315mhz_proper.sub")
print(f"📊 Timing entries: {len(timings)}")
print("🔧 Using: 400μs/800μs tone pattern")
print("🎯 This should create clean ON/OFF tones the Flipper can properly detect")