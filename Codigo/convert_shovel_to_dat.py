import pandas as pd

# Read the Shovel_Samples.csv file
df = pd.read_csv('Shovel_Samples.csv')

# Select and rename columns - just 4 parameters
df_out = pd.DataFrame({
    'X': df['Point Actual X'],
    'Y': df['Point Actual Y'],
    'Z': df['Point Actual Z'],
    'Load': df['Load']
})

# Remove any rows with missing values
df_out = df_out.dropna()

# Write to .dat file in GSLIB format
output_file = 'Shovel_Samples.dat'
with open(output_file, 'w') as f:
    # Write title
    f.write('Shovel Sample Data\n')
    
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