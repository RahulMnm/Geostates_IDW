import pandas as pd

# Read the file manually
input_file = 'GSM_Seam_Compositeset.dat'
output_file = 'GSM_Seam_Compositeset_fixed.dat'

# Read header
with open(input_file, 'r') as f:
    title = f.readline().strip()
    nvars = int(f.readline().strip())
    columns = [f.readline().strip() for _ in range(nvars)]

print(f"Title: {title}")
print(f"Number of variables: {nvars}")
print(f"Columns: {columns}")

# Read data manually and fix inconsistent rows
data_rows = []
with open(input_file, 'r') as f:
    # Skip header
    for _ in range(nvars + 2):
        f.readline()
    
    # Read data rows
    line_num = nvars + 3
    for line in f:
        line = line.strip()
        if not line:
            continue
            
        parts = line.split()
        
        # Expected: DHID X Y Z MOIST DOMCU LithCode MinCode (8 fields)
        if len(parts) == 7:
            # Missing MOIST - insert 0.0 after Z (position 4)
            parts.insert(4, '0.0')
            print(f"Fixed line {line_num}: Added missing MOIST value")
        elif len(parts) == 8:
            # Correct number of fields
            pass
        else:
            print(f"WARNING: Line {line_num} has {len(parts)} fields: {line}")
        
        data_rows.append(parts)
        line_num += 1

# Create DataFrame
df = pd.DataFrame(data_rows, columns=columns)

# Convert numeric columns
for col in ['X', 'Y', 'Z', 'MOIST', 'DOMCU', 'LithCode', 'MinCode']:
    df[col] = pd.to_numeric(df[col], errors='coerce')

# Write fixed file
with open(output_file, 'w') as f:
    f.write(f'{title}\n')
    f.write(f'{nvars}\n')
    f.write('\n'.join(columns) + '\n')
    df.to_csv(f, sep=' ', index=False, header=False, float_format='%.6f')

print(f"\n✓ Fixed file created: {output_file}")
print(f"✓ Total records: {len(df)}")
print(f"\nFirst few records:")
print(df.head(10))