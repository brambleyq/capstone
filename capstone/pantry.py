import pandas as pd

class Pantry:
    def __init__(self, path:str):
        self.data = ["Youth Family Pantry Clients:"]
        self.path = path
        self.df = self.read()
    
    def read(self) -> pd.DataFrame:
        df = pd.read_excel(self.path,index_col=None)
        df = df.rename(columns = {"Youth Family Pantry Clients:":"Student ID"})
        return df
    
    def get_df(self) -> pd.DataFrame:
        return self.df