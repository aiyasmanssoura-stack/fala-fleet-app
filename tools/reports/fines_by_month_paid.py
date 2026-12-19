"""Driver fines by month paid.xlsx  (driver-paid tickets only, by month paid).
NO fleet data in this file (public repo). Get the rows from the database first and save them as a text file,
one ticket per line:  name|paid_date|amount|plate|ticket_no   (name = fines.note, the proper name from the app)
SQL:  select note||'|'||paid_date||'|'||amount::int||'|'||vehicle_as_written||'|'||coalesce(ticket_no,'')
      from fines where kind='Ticket' and note is not null and paid_date is not null order by note, paid_date, id
Company-paid tickets (FBM, no name, Fala Road) have note = null, so they drop out by themselves.
Run:  python3 tools/reports/fines_by_month_paid.py rows.txt   (rows.txt stays out of the repo)
Sheet 1 = SUMIFS by driver and month; sheet 2 = Tickets with a "Paid by company? (type Yes)" column."""
import sys
rows=[l.split('|') for l in open(sys.argv[1],encoding='utf-8').read().strip().split('\n')]
import datetime, collections
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter as L
wb=Workbook(); a=wb.active; a.title='By driver and month'; t=wb.create_sheet('Tickets')
hf=Font(bold=True,color='FFFFFF'); fill=PatternFill('solid',fgColor='1F3A6E')
months=['2026-07','2026-08','2026-09','2026-10','2026-12']
mn={'2026-07':'July 2026','2026-08':'August 2026','2026-09':'September 2026','2026-10':'October 2026','2026-11':'November 2026','2026-12':'December 2026'}
months=['2026-07','2026-08','2026-09','2026-10','2026-11','2026-12']
hd=['Driver name','Month paid','Date paid','Amount (AED)','Plate','Ticket no.','Paid by company? (type Yes)']
t.append(hd)
for n,d,am,pl,tk in rows:
    dt=datetime.date.fromisoformat(d)
    t.append([n,mn[d[:7]],dt,float(am),pl,tk,None])
N=len(rows)+1
for c in t[1]: c.font=hf; c.fill=fill; c.alignment=Alignment(wrap_text=True,vertical='center')
for r in range(2,N+1): t.cell(r,3).number_format='dd-mmm-yyyy'; t.cell(r,4).number_format='#,##0'; t.cell(r,6).number_format='@'
for i,w in enumerate([38,16,14,14,12,20,24],1): t.column_dimensions[L(i)].width=w
t.freeze_panes='A2'; t.auto_filter.ref=f'A1:G{N}'
canon={}
for r in rows: canon.setdefault(r[0].lower(), r[0])
for r in rows: r[0]=canon[r[0].lower()]
names=sorted(canon.values(),key=lambda x:(x.startswith('('),x.lower()))
a.append(['Driver name']+[mn[m] for m in months]+['Total'])
for i,n in enumerate(names,2):
    row=[n]
    for j,m in enumerate(months):
        col=L(2+j)
        row.append(f'=SUMIFS(Tickets!$D$2:$D${N},Tickets!$A$2:$A${N},$A{i},Tickets!$B$2:$B${N},{col}$1,Tickets!$G$2:$G${N},"<>Yes")')
    row.append(f'=SUM(B{i}:{L(1+len(months))}{i})'); a.append(row)
last=len(names)+1; tr=last+1
a.append(['Total']+[f'=SUM({L(2+j)}2:{L(2+j)}{last})' for j in range(len(months)+1)])
for c in a[1]: c.font=hf; c.fill=fill; c.alignment=Alignment(wrap_text=True,horizontal='center',vertical='center')
for c in a[tr]: c.font=Font(bold=True)
for r in range(2,tr+1):
    for c in range(2,len(months)+3): a.cell(r,c).number_format='#,##0;-#,##0;"-"'
a.column_dimensions['A'].width=38
for j in range(2,len(months)+3): a.column_dimensions[L(j)].width=15
a.freeze_panes='B2'
a.cell(tr+2,1,'Names are as saved in the Fala Fleet app (driver records), 19 Dec 2026. Company-paid tickets (FBM, tickets with no name, Fala Road) are left out.').font=Font(italic=True,color='666666')
a.cell(tr+3,1,'Put "Yes" in the last column of the Tickets sheet for a ticket the company paid, and it drops out of this sheet.').font=Font(italic=True,color='666666')
wb.save('Driver fines by month paid.xlsx')
print(len(rows),sum(float(r[2]) for r in rows),len(names))
