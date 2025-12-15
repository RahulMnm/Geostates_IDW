import pandas as pd

# Read the composites.csv file
df = pd.read_csv('bench_composites.csv')

# Select and rename columns to match compo_10.dat format
# Using Mid Depth coordinates as the composite center point
df_out = pd.DataFrame({
    'DHID': df['Sample Site Name'],
    'X': df['Mid Depth X'],
    'Y': df['Mid Depth Y'],
    'Z': df['Mid Depth Z'],
    'Cu': df['Total Copper'],
    'DOMCU': 0,  # Not available in your CSV - using default value 0
    'LithCode': df['Lith Code'].fillna(0),  # Fill NaN with 0
    'MinCode': df['Min Code'].fillna(0)     # Fill NaN with 0
})

# Convert to numeric and handle any remaining NaN values
df_out['DOMCU'] = pd.to_numeric(df_out['DOMCU'], errors='coerce').fillna(0).astype(int)
df_out['LithCode'] = pd.to_numeric(df_out['LithCode'], errors='coerce').fillna(0).astype(int)
df_out['MinCode'] = pd.to_numeric(df_out['MinCode'], errors='coerce').fillna(0).astype(int)

# Write to .dat file in GSLIB format
output_file = 'bench_composites.dat'
with open(output_file, 'w') as f:
    # Write title
    f.write('Composite Data\n')
    
    # Write number of variables
    f.write(f'{len(df_out.columns)}\n')
    
    # Write variable names
    for col in df_out.columns:
        f.write(f'{col}\n')
    
    # Write data (space-delimited)
    df_out.to_csv(f, sep=' ', index=False, header=False, float_format='%.6f')

print(f"✓ Conversion complete!")
print(f"✓ Created: {output_file}")
print(f"✓ Records: {len(df_out)}")
print(f"\nFirst few records:")
print(df_out.head())
print(f"\nColumn summary:")
print(df_out.describe())