import pandas as pd

# Load the Excel file
file_path = r'PATH/TO/lsoa-data.xls'
sheet_name = 'iadatasheet1'

# Read the specified worksheet using xlrd for .xls files
data = pd.read_excel(file_path, sheet_name=sheet_name, header=2, engine='xlrd')

# Print original column names for inspection
print("Original columns:", data.columns.tolist())

# Extract the relevant parts of the data
geo_data = data.iloc[:, :2]
pop_data_all_ages = data.iloc[:, 2:15]
pop_data_0_15 = data.iloc[:, 15:28]
pop_data_16_29 = data.iloc[:, 28:41]
pop_data_30_44 = data.iloc[:, 41:54]
pop_data_45_64 = data.iloc[:, 54:67]
pop_data_65_plus = data.iloc[:, 67:80]
pop_data_working_age = data.iloc[:, 80:93]

# Print column names of each age group for verification
print("Pop data all ages columns:", pop_data_all_ages.columns.tolist())
print("Pop data 0-15 columns:", pop_data_0_15.columns.tolist())
print("Pop data 16-29 columns:", pop_data_16_29.columns.tolist())
print("Pop data 30-44 columns:", pop_data_30_44.columns.tolist())
print("Pop data 45-64 columns:", pop_data_45_64.columns.tolist())
print("Pop data 65+ columns:", pop_data_65_plus.columns.tolist())
print("Pop data working age columns:", pop_data_working_age.columns.tolist())

# Prepare the Geography table
geography = geo_data.rename(columns={'Codes': 'geo_id', 'Names': 'geo_name'}).drop_duplicates()

# Prepare the Age table
age_ranges = {
    'All Ages': 'ar1',
    '0 - 15': 'ar2',
    '16 - 29': 'ar3',
    '30 - 44': 'ar4',
    '45 - 64': 'ar5',
    '65+': 'ar6',
    'Working-age': 'ar7'
}

age = pd.DataFrame(list(age_ranges.items()), columns=['age_range', 'age_range_id'])
age = age[['age_range_id', 'age_range']]

# Prepare the Year table
years = [int(float(year)) for year in pop_data_all_ages.columns]
print("Years:", years)  # Print years for verification
year = pd.DataFrame(years, columns=['year'])

# Prepare the Population table
def melt_population_data(pop_data, age_range_id):
    pop_data['geo_id'] = geo_data['Codes']
    pop_data_melted = pop_data.melt(id_vars=['geo_id'], var_name='year', value_name='population')
    pop_data_melted['year'] = pop_data_melted['year'].apply(lambda x: int(float(x)))
    pop_data_melted['age_range_id'] = age_range_id
    return pop_data_melted

pop_all_ages = melt_population_data(pop_data_all_ages, 'ar1')
pop_0_15 = melt_population_data(pop_data_0_15, 'ar2')
pop_16_29 = melt_population_data(pop_data_16_29, 'ar3')
pop_30_44 = melt_population_data(pop_data_30_44, 'ar4')
pop_45_64 = melt_population_data(pop_data_45_64, 'ar5')
pop_65_plus = melt_population_data(pop_data_65_plus, 'ar6')
pop_working_age = melt_population_data(pop_data_working_age, 'ar7')

population = pd.concat([pop_all_ages, pop_0_15, pop_16_29, pop_30_44, pop_45_64, pop_65_plus, pop_working_age])
population = population[['geo_id', 'age_range_id', 'year', 'population']]

# Check for missing values
print("Missing values in population data:", population.isnull().sum())

# Save the data to CSV files
geography.to_csv('geography.csv', index=False)
age.to_csv('age.csv', index=False)
year.to_csv('year.csv', index=False)
population.to_csv('population.csv', index=False)

print("CSV files have been created successfully.")
