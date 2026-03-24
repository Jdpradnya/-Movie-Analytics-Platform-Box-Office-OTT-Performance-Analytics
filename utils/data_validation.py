def validate_dataframe(df, required_columns):
    
    valid_df = df.dropna(subset=required_columns)
    
    rejected_df = df.subtract(valid_df)

    return valid_df, rejected_df