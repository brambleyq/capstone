import pandas as pd
import seaborn as sns
import openpyxl
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from capstone.pantry import Pantry
from capstone.afterschool import Afterschool
from capstone.nana import Nana
from capstone.program import Youth, Youth_Info

def youth_pres(row:pd.Series) -> bool:
    ap = row["Attendance Aft"]
    yp = row["Sessions"]
    a = ap =='P' or ap == 'L'
    y = yp == 1
    if pd.isna(ap) and pd.isna(yp):
        return pd.NA
    if y or a:
        return True
    return False     

def nana_pres(at:str) -> bool:
    if pd.isna(at):
        return False
    if at != 'A':
        return True
    return False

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

def generate_streak_sheet(youth_and_attendance:pd.DataFrame,data:pd.DataFrame):
    """makes the average concurrent days that a student attended
    youth program 

    Args:
        youth_and_attendance (pd.DataFrame): youth attendance data for after school and other
        youth programs
        Student ID: unique id for each student
        Date:       day of attendance by that student
        Sessions:   1,0,nan representing present, absent, no data
    """
    ydf = youth_and_attendance[youth_and_attendance["Attendance"]>0]
    at_streak_ave = []
    for s in ydf["Student ID"].unique():
        cur_streak  = 0
        num_streaks = 0
        for d in ydf["Date"].unique():
            if s in ydf[ydf["Date"] == d]["Student ID"].values:
                cur_streak += 1
                if cur_streak == 1:
                    num_streaks += 1
            else:
                cur_streak = 0
        if num_streaks == 0:
            at_streak_ave.append({"Student ID":s,"Streak Mean":0})
        else:
            at_streak_ave.append({"Student ID":s,"Streak Mean":(ydf["Student ID"]==s).sum()/num_streaks})

    student_ave_df = pd.DataFrame(at_streak_ave)
    student_ave_df = pd.merge(student_ave_df,data[["Student ID", "School"]],"left","Student ID")
    student_ave_df.to_excel("data/streak.xlsx")

def generate_by_student(data:pd.DataFrame,all:pd.DataFrame):
    df = pd.merge(data[["Student ID","Pantry"]],all,"right","Student ID")
    df["Pantry"] = df["Pantry"].fillna(0)
    df["Attendance"] = df.apply(youth_pres,axis=1)
    df["Attendance Nana"] = df["Attendance Nana"].apply(nana_pres)
    pa = df.loc[df["Pantry"]]
    npa = df.loc[df["Pantry"].apply(lambda r:not r)]
    pa = pa.groupby("Student ID")[["Attendance","Attendance Nana"]].sum().reset_index(0)
    pa["Pantry"] = [True]*len(pa)
    npa = npa.groupby("Student ID")[["Attendance","Attendance Nana"]].sum().reset_index(0)
    npa["Pantry"] = [False]*len(npa)
    df = pd.concat((pa,npa))
    df = df.rename(columns={"Attendance":"Attendance Youth"})
    df = pd.merge(df,data[["Student ID","School"]],"left","Student ID")
    df.to_excel("data/by_student.xlsx")

def generate_by_school(data:pd.DataFrame,all:pd.DataFrame):
    df = pd.merge(all,data,"left","Student ID")
    df["Attendance"] = df.apply(youth_pres,axis=1)
    df = df[["Student ID","Date","School","Pantry","Attendance"]]
    
    # total attendance for each school
    dfa = df.groupby("School")[["Attendance","Pantry"]].sum().reset_index(level=[0])
    # unique students attendacne for each school
    dfs = df.groupby("School")["Student ID"].apply(lambda row:len(row.unique())).reset_index(level=[0]).rename(columns={"Student ID":"Students"})
    dft = pd.merge(dfa,dfs,"outer")[["School","Attendance","Students"]]
    # how many students at each school have students in the food pantry
    df = data.groupby("School")["Pantry"].sum().reset_index(0)
    df = pd.merge(dft,df,"outer")
    df.to_excel("data/by_school.xlsx")

def main():
    rd = Afterschool("data/Afterschool Program Attendance 2025-2026.xlsx",("October","November","December","January"))
    na = Nana("data/Nanna Transportation Program Attendance.xlsx",("September","October","November","December","January"))
    yti = Youth_Info("data/Student Attendance_Aug_Dec25.xlsx")
    yt = Youth("data/Student Attendance_Aug_Dec25.xlsx",("December 2025","November 2025", "October 2025", "September 2025", "August 2025"))
    pt = Pantry("data/Program and Pantry.xlsx")
    aft_sch_df = rd.get_df()
    nana_df = na.get_df()
    youth_df = yt.get_df()
    youth_info_df = yti.get_df()
    pantry_df = pt.get_df()
    
    # data = pd.merge(aft_sch_df,nana_df,"outer",["Student ID"])[["Student ID", "School", "Bus #"]]
    # data = data.dropna(subset="Student ID")
    # data = pd.merge(data,youth_info_df,"outer",["Student ID"])[["Student ID", "School", "Bus #", "Sex", "Grade Level", "School District", "Provider", "Facility Name", "Program Type"]]
    # data = data.dropna(subset="Student ID")
    # data = data.drop_duplicates()
    # data["Pantry"] = data["Student ID"].isin(pantry_df["Student ID"])
    # data.to_csv("data/Student Data.csv")
    # data.to_excel("data/Student Data.xlsx")
    data = pd.read_csv("data/Student Data.csv")
    
    # all = pd.merge(aft_sch_df,nana_df,"outer",["Student ID","Date"],suffixes=(" Aft"," Nana"))
    # all = pd.merge(youth_df,all,"outer",["Student ID","Date"],suffixes=(" Yth",""))[["Student ID","Date","Attendance Aft","Attendance Nana","Sessions"]]
    # all = all[~all["Student ID"].isna()]
    # all = all[all["Student ID"].apply(str.strip) != '']
    # all.to_csv("data/Student Attendance.csv")
    # all.to_excel("data/Student Attendance.xlsx")
    all = pd.read_csv("data/Student Attendance.csv")
    # print(all)
    mapper = {date:i+1 for i,date in enumerate(all["Date"].unique())}
    all["Program Day"] = all["Date"].map(mapper)
    all["Attendance"] = all.apply(youth_pres,axis=1)
    all["Nana"] = all["Attendance Nana"].apply(nana_pres)

    # generate_by_student(data,all)

    # mean attendance of each week only counting the number of days of actual program
    df = all[~all["Date"].isna()]
    df["Attendance"] = df["Sessions"]
    df["Attendance"] = df.apply(youth_pres,axis=1)
    df = df.dropna(subset=["Attendance"])

    df = df.groupby("Date")["Attendance"].sum().reset_index(0)
    df['Date'] = pd.to_datetime(df['Date'])
    df = df.groupby(pd.Grouper(key="Date",freq='W'))["Attendance"].mean().reset_index(0)


    # # only arlington each students attendance of the both nana and after school
    df = data[~data["Student ID"].isna()]
    df  = df[df["School"] == "Arlington K-8"]

    # df = pd.merge(df[["Student ID"]],all,"inner","Student ID")
    # df["Attendance"] = df["Attendance Nana"] == "P"
    # df = df.groupby("Student ID")["Attendance"].sum().reset_index(level=0)
    # df = pd.merge(df,data[["Student ID","School"]],"inner","Student ID")
    # df = df[df["Attendance"] > 0 ]
    
    # # only arlington student's attendnace of the after school program that do not use the nana program
    # df = data[~data["Student ID"].isna()]
    # df  = df[df["School"] == "Arlington K-8"]

    # df = pd.merge(df[["Student ID"]],all,"inner","Student ID")
    # df["Attendance"] = df["Sessions"]
    # df["Attendance"] = df.apply(youth_pres,axis=1)
    # df["Attendance"] = df["Attendance"] & ~(df["Attendance Nana"] == 'P')
    # df = df.groupby("Student ID")["Attendance"].sum().reset_index(level=0)
    # df = pd.merge(df,data[["Student ID","School"]],"inner","Student ID")
    # df = df[df["Attendance"] > 0 ]
    
    # # per child attendance 
    # df = data[~data["Student ID"].isna()]
    
    # df = pd.merge(df[["Student ID"]],all,"inner","Student ID")
    # df["Attendance"] = df["Sessions"]
    # df["Attendance"] = df.apply(youth_pres,axis=1)
    # df = df.groupby("Student ID")["Attendance"].sum().reset_index(level=0)
    # df = pd.merge(df,data[["Student ID","School"]],"inner","Student ID")
    
    no_date = all[all["Date"].isna()]
    
    all = all[~all["Date"].isna()]

    all = all.drop_duplicates(("Student ID","Date"))

    all["Attendance"] = all.apply(present,axis=1)
    all.to_excel("data/Attendance.xlsx")
    # all = all[all["Attendance"] != 'A']
    # all = all.dropna(subset="Attendance")
    first = all["Date"].min()
    # all["Day"] = all["Date"].apply(lambda d:(d-first).days)
    
    # print(all[(all["Attendance Nana"]=='P') & ~(all["Attendance Aft"]=='P')])

    all = all[all["Attendance"] != 'A']

    # se
    # perate based on school and compare
    # seperate based on the individual students

    # fig,ax = plt.subplots()


    
    generate_streak_sheet(df,data)
    


    nana_df_d = nana_df[["Student ID","Date","Attendance"]]
    nana_df_d = nana_df_d.dropna()
    nana_df_d = nana_df_d[nana_df_d["Attendance"] != 'A'][["Student ID","Date"]]
    # ydf = ydf[ydf["School"] != "Arlington K-8"]

    df = pd.concat([all,nana_df_d])[["Student ID", "Date"]]

    df = df.drop_duplicates(keep=False)

    df = pd.merge(df,all,"inner",["Student ID","Date"])

    df = all.groupby(["Date","School"])[["Attendance"]].sum().reset_index(level=[0,1])


    order =[       'Arlington K-8',    'Beechwood PreK-5',         'Concord K-5',
       'Grandview K-5',     'South Hills 6-8',      'Urban Pathways',
 'West Liberty Prek-5',      'Carmalt PreK-8',       'Fulton PreK-5',
        'Cyber School',      'Concord PreK-5'    ]
    df = df.sort_values("Date")
    df = pd.merge(df,nana_df[["Date"]],"inner",["Date"])
    df = df[df["Attendance"]>0]
    
    sns.stripplot(df,x="Date",y="Attendance",hue="School",alpha=.5,hue_order=order,dodge=True)
    plt.ylim(-3,23)
    plt.xticks(rotation=30)
    ax.legend(loc="center",bbox_to_anchor=(1.1,.5))
    ax.xaxis.set_major_locator(mdates.WeekdayLocator())
    plt.show() 
    
    print(ydf)


    # order = ("F:N:Y","F","F:Y","Y","Y:N","N","F:N")
    # palette = {"F:N:Y":"brown","F":"red","F:Y":"orange","Y":"yellow","Y:N":"green","N":"blue","F:N":"purple"}
    # sns.histplot(all,x="Date",hue="Attendance",hue_order=order,palette=palette,binwidth=.99,multiple="stack")
    # plt.xticks(rotation=30)
    # # plt.xlim(first,last)
    # plt.show()
    # print()



    # by_dates = nana_df[['Day',"Present"]].groupby('Day').sum()
    # by_dates = by_dates[by_dates["Present"] > 0]
    # sns.boxplot(by_dates,x="Day",y="Present")
    # plt.show()
    

    


if __name__ == "__main__":
    main()