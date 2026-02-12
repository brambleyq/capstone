import pandas as pd
import seaborn as sns
import openpyxl
from matplotlib import pyplot as plt
from capstone.afterschool import Afterschool
from capstone.nana import Nana
from capstone.program import Youth, Youth_Info

        

def present(row:pd.Series) -> str:
    ap = row["Attendance Aft"]
    np = row["Attendance Nana"]
    yp = row["Sessions"]
    a = ap =='P' or ap == 'L'
    n = np =='P' or np == 'E' or np == 'H'
    y = yp > 0
    if pd.isna(ap) and pd.isna(np) and pd.isna(yp):
        return 'A'
    if a and n and y:
        return "F:N:Y"
    if a and n:
        return "F:N"
    if a and y:
        return "F:Y"
    if n and y:
        return "N:Y"
    if a:
        return "F"
    if n:
        return "N"
    if y:
        return "Y"
    return "A"

def main():
    rd = Afterschool("data/Afterschool Program Attendance 2025-2026.xlsx",("October","November","December","January"))
    na = Nana("data/Nanna Transportation Program Attendance.xlsx",("September","October","November","December","January"))
    yti = Youth_Info("data/Student Attendance_Aug_Dec25.xlsx")
    yt = Youth("data/Student Attendance_Aug_Dec25.xlsx",("December 2025","November 2025", "October 2025", "September 2025", "August 2025"))
    aft_sch_df = rd.get_df()
    nana_df = na.get_df()
    youth_df = yt.get_df()
    youth_info_df = yti.get_df()
    
    data = pd.merge(aft_sch_df,nana_df,"outer",["Student ID"])[["Student ID", "School", "Bus #"]]
    data = data.dropna(subset="Student ID")
    data = pd.merge(data,youth_info_df,"outer",["Student ID"])[["Student ID", "School", "Bus #", "Sex", "Grade Level", "School District", "Provider", "Facility Name", "Program Type"]]
    data = data.dropna(subset="Student ID")
    data = data.drop_duplicates()
    # data.to_excel("data/Student Data.xlsx")
    
    all = pd.merge(aft_sch_df,nana_df,"outer",["Student ID","Date"],suffixes=(" Aft"," Nana"))
    all = pd.merge(youth_df,all,"outer",["Student ID","Date"],suffixes=(" Yth",""))[["Student ID","Date","Attendance Aft","Attendance Nana","Sessions"]]
    all = all[~all["Student ID"].isna()]
    all = all[all["Student ID"].apply(str.strip) != '']
    all.to_csv("data/Student Attendance.csv")
    all.to_excel("data/Student Attendance.xlsx")
    print(all)

    
    


    
    
    no_date = all[all["Date"].isna()]
    
    all = all[~all["Date"].isna()]

    all = all.drop_duplicates(("Student ID","Date"))

    all["Attendance"] = all.apply(present,axis=1)
    all.to_excel("data/Attendance.xlsx")
    # all = all[all["Attendance"] != 'A']
    # all = all.dropna(subset="Attendance")
    first = all["Date"].min()
    all["Day"] = all["Date"].apply(lambda d:(d-first).days)
    
    print(all[(all["Attendance Nana"]=='P') & ~(all["Attendance Aft"]=='P')])

    all = all[all["Attendance"] != 'A']

    # se
    # perate based on school and compare
    # seperate based on the 

    order = ("F:N:Y","F","F:Y","Y","Y:N","N","F:N")
    palette = {"F:N:Y":"brown","F":"red","F:Y":"orange","Y":"yellow","Y:N":"green","N":"blue","F:N":"purple"}
    sns.histplot(all,x="Date",hue="Attendance",hue_order=order,palette=palette,binwidth=.99,multiple="stack")
    plt.xticks(rotation=30)
    # plt.xlim(first,last)
    plt.show()
    print()



    # by_dates = nana_df[['Day',"Present"]].groupby('Day').sum()
    # by_dates = by_dates[by_dates["Present"] > 0]
    # sns.boxplot(by_dates,x="Day",y="Present")
    # plt.show()
    

    


if __name__ == "__main__":
    main()