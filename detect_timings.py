sequences = [
"101010101010000000010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101 [Pause: 76554 samples]",
"101010101010000000010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101 [Pause: 77212 samples]",
"101010101010000000010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101 [Pause: 77212 samples]",
"101010101010000000010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101 [Pause: 0 samples]"
]
def calculate_timing_from_samples():
    """Calculate actual timing from your sample data"""
    # Your URH sample rate (check in URH: File -> Info or Recording settings)
    sample_rate = 1000000  # Common values: 2.4MHz, 4MHz, etc.
    
    # Calculate total signal duration from your samples
    total_samples = 520479  # From your URH output: "3570546 selected 2.38 s"
    total_seconds = .347     # From your URH output
    
    # Calculate actual sample rate (more accurate)
    actual_sample_rate = total_samples / total_seconds
    print(f"Actual sample rate: {actual_sample_rate:.0f} Hz")
    
    # Calculate bit period from your pattern
    bits_per_sequence = 128  # Count the bits in your sequence
    total_bits = bits_per_sequence * len(sequences)  # Total bits across all sequences
    
    # Time per complete bit (high + low)
    bit_period_seconds = total_seconds / total_bits
    bit_period_microseconds = bit_period_seconds * 1_000_000
    
    print(f"Bit period: {bit_period_microseconds:.0f} microseconds per complete bit")
    
    # For OOK signals, common duty cycles:
    # Option 1: 50/50 (equal high/low for both bits)
    # Option 2: 33/66 (1/3 high, 2/3 low for '0', and vice versa for '1')
    # Option 3: 25/75 (1/4 high, 3/4 low for '0', and vice versa for '1')
    
    # Let's calculate for common duty cycles
    duty_cycle_33 = {
        '0_high': int(bit_period_microseconds * 0.33),
        '0_low': int(bit_period_microseconds * 0.67),
        '1_high': int(bit_period_microseconds * 0.67), 
        '1_low': int(bit_period_microseconds * 0.33),
    }
    
    duty_cycle_25 = {
        '0_high': int(bit_period_microseconds * 0.25),
        '0_low': int(bit_period_microseconds * 0.75),
        '1_high': int(bit_period_microseconds * 0.75),
        '1_low': int(bit_period_microseconds * 0.25),
    }
    
    duty_cycle_50 = {
        '0_high': int(bit_period_microseconds / 2),
        '0_low': int(bit_period_microseconds / 2),
        '1_high': int(bit_period_microseconds / 2),
        '1_low': int(bit_period_microseconds / 2),
    }
    
    return {
        'bit_period': int(bit_period_microseconds),
        '33_67_ratio': duty_cycle_33,
        '25_75_ratio': duty_cycle_25,
        '50_50_ratio': duty_cycle_50,
        'sample_rate': actual_sample_rate
    }

# Run the detection
timing_info = calculate_timing_from_samples()
print("=== TIMING DETECTION RESULTS ===")
print(f"Sample Rate: {timing_info['sample_rate']:.0f} Hz")
print(f"Bit Period: {timing_info['bit_period']} μs")
print("\nRecommended timing combinations:")
print("1:2 Ratio (33/67):", timing_info['33_67_ratio'])
print("1:3 Ratio (25/75):", timing_info['25_75_ratio']) 
print("1:1 Ratio (50/50):", timing_info['50_50_ratio'])