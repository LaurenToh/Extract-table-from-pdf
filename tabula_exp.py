import tabula
import pandas as pd
import re

# Try multiple extraction methods
# tabula.convert_into_by_batch( input_dir= ".",
#                     output_path="output.csv", 
#                     output_format='csv', 
#                     pages=3, stream= True, guess= False)

pages = [3,4,5]
ls = []

for page in pages:
    df = pd.DataFrame()
    df = tabula.read_pdf(input_path="experiment.pdf", output_format= 'dataframe', pandas_options={'header':None, 'names': ['Col1', 'Col2']} ,
                         pages=page, stream= True, guess= False)
    print("✓ Data extracted to output.csv")
    print(df)

    # The output of read_pdf is a list of len 1 with df inside
    df = df[0]
    statement_number_df = df[df['Col2'].str.contains('STATEMENT NUMBE', na = False)].copy()
    statement_number_before = statement_number_df.iloc[0,1]
    statement_number = re.match(r'STATEMENT NUMBER[:\s]+([\-\d]+)', statement_number_before).group(1)
    print(statement_number)
    # Remove empty rows
    temp = df[df['Col1'].notna()] 
    date = temp.iloc[0, 0]
    cols = temp.iloc[0, 1]

    temp = temp.iloc[1:, :].copy()  # Remove header row


    extracted_cols = cols.split(' ')

    k = ['Invoice', 'Number', 'Time In', 'Time Out', 'Net Weight', 'Amount']
    # print(k)


    new_columns = ['Date'] + k

    def smart_split(text):
        # Split text but keep am/pm attached to times
        pattern = r'\S+(?:\s+(?:am|pm))?'
        matches = re.findall(pattern, text, re.IGNORECASE)
        return [m.strip() for m in matches]

    split_data = temp['Col2'].apply(smart_split)
    # output = pd.DataFrame(columns=new_columns)

    for idx, newcol in enumerate(k):
        temp[newcol] = split_data.apply(lambda x, i=idx: x[i] if i < len(x) else None)

    temp.drop(columns=['Col2'], inplace=True)
    temp.reset_index(drop=True, inplace=True)
    temp.rename(columns={'Col1': 'Date'}, inplace=True)
    temp['statement_number'] = statement_number
    ls.append(temp)
    # print(temp)

output = pd.DataFrame()
output = pd.concat(ls, axis=0, ignore_index=True)

output.reset_index(drop=True, inplace=True)
print(output)

output.to_csv('output.csv', index=False)