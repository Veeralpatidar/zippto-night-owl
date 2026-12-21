from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as m
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
import pandas as pd, textwrap, re, zipfile, io

for name, file in [("R", "inter/Inter_400Regular"), ("B", "dm-sans/DMSans_700Bold")]:
    m.registerFont(
        TTFont(
            name, io.BytesIO(zipfile.ZipFile("report-fonts.zip").read(file + ".ttf"))
        )
    )


def render(filename,limit):
    c=Canvas(filename,pagesize=(620,870))
    c.setTitle("Zippto Night Owl | Should we keep delivering at night?")
    c.setAuthor("Veeral Patidar")
    dark='#192F3E'; muted='#475E6C'; teal='#00685C'; pale='#EDF6F3'; red='#A23A27'
    def text(x,y,s,z=15,f='R',col=dark,right=False):
        w=m.stringWidth(s,f,z)
        if right:x-=w
        assert 0<x and x+w<608 and y<862,(s,x,w,y)
        c.setFont(f,z);c.setFillColor(col);c.drawString(x,870-y,s)
    def rect(x,y,w,h,col):
        c.setFillColor(col);c.rect(x,870-y-h,w,h,fill=1,stroke=0)
    def para(y,s,z=15,x=44,w=532,col=dark):
        for line in simpleSplit(s,'R',z,w):
            text(x,y,line,z,'R',col);y+=z*1.47
        return y
    def heading(y,s):text(44,y,s,19,'B')
    def page(section,title):
        n=c.getPageNumber()
        c.bookmarkPage(str(n));c.addOutlineEntry(title,str(n))
        text(44,44,'Zippto Night Owl',14,'B',teal)
        text(576,44,section,12,'R',muted,True)
        rect(44,60,532,1,'#CFDCD9')
        text(44,107,title,29,'B')
        rect(44,814,532,1,'#CFDCD9')
        for x,s,url in [(44,'Open dashboard','https://zippto-night-owl-veeral.streamlit.app/'),(188,'View code','https://github.com/Veeralpatidar/zippto-night-owl')]:
            text(x,841,s,12,'B',teal);c.linkURL(url,(x,23,x+117,45))
        text(576,841,f'Veeral Patidar     /     {n} of {limit}',11.5,'R',muted,True)
    def grid(y,rows,ends,h=38,size=14):
        for i,row in enumerate(rows):
            if i==0:rect(44,y,532,h,pale)
            for j,v in enumerate(row):
                z=size if i else size-0.5
                f='B' if not i else 'R'
                x=54 if not j else ends[j-1]
                end=x+m.stringWidth(v,f,z) if not j else x
                if j:assert x-m.stringWidth(v,f,z)>last+5,(v,row,last,x)
                last=end
                text(x,y+h/2+z*.34,v,z,f,teal if not i else dark,bool(j))
            y+=h
            rect(44,y,532,.6,'#D4DFE1')
        return y
    page('CFO memo    /    28 Sep – 22 Nov 2026','Night delivery lost ₹6.32 lakh')
    para(150,'Bring back the ₹25 delivery fee and pause expansion. Keep a paid pilot in Bengaluru and test fewer overnight shifts in Mumbai, Gurugram and Hyderabad.',17)
    def reason(y,num,title,body):
        text(44,y,num,17,'B',teal);text(84,y,title,18,'B')
        assert para(y+29,body,15,84,492)<y+122
    reason(270,'01','Each night delivery lost ₹21.52','After riders and packaging, each order left ₹48.71 to pay for the store. Keeping the store open cost ₹70.23 per order. Day orders contributed ₹97.17 each.')
    reason(406,'02','Bengaluru came closest to covering costs','Bengaluru lost ₹1.77 per night order and Mumbai lost ₹9.41. Gurugram and Hyderabad lost more than ₹50 each. A single rule for all four cities would miss this difference.')
    reason(542,'03','Free delivery brought orders at a cost','The waiver raised night orders per assigned user by 14.85%. Night contribution before store costs fell by ₹12.48 per user. The order gap faded by week eight.')
    rect(44,670,532,124,pale)
    text(60,699,'Review the pilot after four weeks',17,'B',teal)
    para(727,'Keep a shift if it covers its cost without slowing deliveries. Check whether customers switch to daytime orders or leave, and confirm which staffing costs Zippto can actually save.',14.3,60,496)
    c.showPage()
    if limit==1:return c.save()
    page('Unit economics','Why did nights lose money?')
    para(149,'The average store handled 32.75 orders a night. At the observed mix of baskets and fees, it needed 48 whole orders to cover a ₹2,300 shift.')
    grid(208,[['Per delivered order','Day','Night'],['Basket value','₹575.30','₹475.08'],['Discount','₹11.73','₹10.84'],['Delivery fee collected','₹15.00','₹11.58'],['Revenue after discounts and fees','₹138.99','₹113.71'],['Rider and packaging','₹41.81','₹65.00'],['Overnight store cost','₹0.00','₹70.23'],['Contribution per order','+₹97.17','−₹21.52']],[439,565],34)
    para(508,'Zippto earns 22% of the discounted basket plus the fee. Packaging costs ₹7. Riders cost ₹58 at night and ₹34.81 on average by day. The cost sheet lists no daytime store charge.',14)
    heading(606,'Night losses by city')
    for i,(city,val) in enumerate([('Bengaluru',1.77),('Mumbai',9.41),('Gurugram',50.65),('Hyderabad',52.14)]):
        y=642+i*34
        text(44,y,city);rect(170,y-12,val*5.85,13,'#BB5741')
        text(566,y,f'−₹{val:.2f}',15,'B',red,True)
    text(44,792,'29,343 deliveries across 896 shifts. All 16 stores had orders every night.',12.5,'R',muted)
    c.showPage()
    page('Free delivery experiment','Did free delivery build a habit?')
    para(150,'The fee waiver increased orders at first. By week eight, paying and non-paying users ordered at almost the same rate. Eight weeks cannot tell us whether the habit will last.')
    heading(248,'Extra night orders per 1,000 assigned users')
    text(44,275,'Free delivery group minus the group charged ₹25',13.5,'R',muted)
    for i,v in enumerate(pd.read_csv('out/weeks.csv').Delta[:8]*1000):
        x=76+i*66
        rect(x-18,467-max(0,v*5),36,max(.6,abs(v*5)),teal if v>0 else red)
        text(x-18,456-max(0,v*5),f'{v:.1f}' if i<7 else '≈ 0',13,'B')
        text(x-15,490,f'W{i+1}',13,'R',muted)
    rect(44,467,532,1,'#ACBFBC')
    grid(524,[['Over eight weeks','Free','₹25 fee'],['Assigned users','21,098','20,902'],['Bought at night','21.53%','21.18%'],['Night orders per assigned user','0.747','0.650'],['Average night basket','₹475.54','₹474.54'],['Night contribution per user¹','₹27.82','₹40.30']],[447,564],34)
    para(757,'¹ Before store costs. From the first four weeks to the last four, the gap fell by 11.9 orders per 1,000 users per week (95% interval for the drop, 7.9 to 15.9).',13.5,col=muted)
    c.showPage()
    if limit==3:return c.save()
    page('Data quality','How we counted deliveries')
    para(150,'One raw row can be a purchase, a refund or a duplicate. We counted each real delivery once, using the time the customer placed the order.')
    grid(215,[['Step','Set aside','Rows left'],['Raw events over 16 weeks','—','340,249'],['Remove duplicate IDs','3,702','336,547'],['Exclude test events','900','335,647'],['Exclude cancellations','8,661','326,986'],['Link refunds to their orders','10,005','316,981'],['Keep deliveries since launch','143,255','173,726']],[434,565],35)
    for y,h,b in [(507,'Time zones','Converting 102,224 UTC timestamps to Indian time changed 17,710 day or night labels and 201 launch labels. Night runs from midnight up to 4 am IST. Exactly 4 am counts as day.'),(619,'City names and test orders','Store IDs resolved 13 spellings into four cities. This corrected 102,359 raw labels. The 917 test rows included 17 duplicates. All 171 rows with discounts above basket value were tests.'),(732,'Refunds and promotions','All 10,005 refunds reduced net sales. The cost sheet excludes them from margin. All 259,991 deliveries without a code had zero discount.')]:
        heading(y,h);para(y+27,b,13.9)
    c.showPage()
    page('Experiment details','How certain are the results?')
    para(150,'The fee waiver raised night orders per assigned user by 14.85%. The 95% confidence interval for that increase is 10.09% to 19.83%.')
    heading(232,'Free delivery minus the ₹25 fee')
    grid(256,[['Measure','Change','95% interval','p-value'],['Night orders per user','+0.097','0.067 to 0.126','<0.001'],['Night conversion¹','+0.35','−0.43 to 1.14','0.377'],['Night basket (₹)','+0.99','−4.21 to 6.19','0.708'],['Night margin per user² (₹)','−12.48','−14.16 to −10.80','<0.001'],['Day orders per user','+0.033','−0.026 to 0.091','0.275'],['All margin per user² (₹)','−7.47','−13.77 to −1.16','0.020']],[320,489,566],37,13)
    para(542,'¹ Share with a night order, in percentage points.   ² Before store costs. The intervals for conversion and basket size include zero, so their direction is uncertain.',13.3,col=muted)
    heading(634,'Did the groups start out alike?')
    para(662,'Group sizes, city mix, prior spending and order counts looked similar. A slightly larger share of the free group had ordered before launch (86.8% versus 85.8%). This difference warrants caution when interpreting small effects.',14)
    para(766,'We included all 42,000 users, even those with no orders. Tests use customer-level variation. Night orders per user was the primary measure.',12.8,col=muted)
    c.showPage()
    page('Planning and checks','What should we plan for next?')
    para(150,'Plan for 3,538 night deliveries each week if fees, staffing and hours stay the same. That adds up to 14,152 over four weeks.',16)
    grid(218,[['Week starting','Night deliveries'],['23 November 2026','3,538'],['30 November 2026','3,538'],['7 December 2026','3,538'],['14 December 2026','3,538']],[561],33)
    for y,h,b in [(426,'Why repeat the latest week?','On earlier weeks, repeating the last week gave 1.27% weighted absolute error. Using a four-week average gave 3.44%. Only one test covered four full weeks. Revisit the forecast if the fee changes.'),(553,'Do night buyers also order more by day?','Night buyers and other users both averaged about 3.44 daytime orders after launch. People chose whether to buy at night, so this comparison cannot establish cause.'),(678,'Where did AI make a mistake?','AI helped draft SQL, tests and the dashboard. Its first query put 33,540 daytime orders in launch week. Counting seven days from 28 September corrected that to 18,008. An independent Pandas check matched all 12 answers.')]:
        heading(y,h);para(y+29,b,14.2)
    c.showPage()
    qas = [
        (
            "How many orders were delivered over 16 weeks?",
            "316,981 deliveries after cleaning.",
        ),
        (
            "Which city had the highest sales after refunds?",
            "1. Bengaluru   ₹3,21,23,771.74\n2. Mumbai   ₹2,91,64,027.49\n3. Gurugram   ₹1,70,17,372.66\n4. Hyderabad   ₹1,68,15,852.52",
        ),
        (
            "What share of orders came at night?",
            "16.89%   ·   29,343 of 173,726 deliveries.",
        ),
        (
            "How much did people spend per order?",
            "Night   ₹475.08      /      Day   ₹575.30",
        ),
        (
            "What percentage arrived within the promised time?",
            "Night   80.31%      /      Day   66.58%",
        ),
        (
            "How much did Zippto make or lose per delivery?",
            "Night   ₹21.52 loss      /      Day   ₹97.17 gain",
        ),
        (
            "Which city lost the most per night order?",
            "Hyderabad lost ₹52.14 per delivery.",
        ),
        (
            "How many night buyers ordered at least twice?",
            "85.72%   ·   7,687 of 8,968 night buyers.",
        ),
        (
            "What share of basket value was refunded?",
            "Night   2.72%      /      Day   1.81%",
        ),
        (
            "How many duplicate rows did we remove?",
            "3,702 extra rows across all event IDs.",
        ),
        ("How many raw rows used UTC?", "102,224 rows before cleaning."),
        (
            "Did free delivery increase orders per assigned user?",
            "Free   0.746706      /      Control   0.650129      /      Lift   14.85%",
        ),
    ]
    for i, ((q, ans), sql) in enumerate(zip(qas, pd.read_csv("out/answers.csv").SQL)):
        if i%3==0:
            page('DuckDB queries',f'Questions {i+1}–{i+3}')
            para(144,'Run clean.sql first. Questions 2–9 and 12 use deliveries since 28 September 2026.',13.3,col=muted)
            y=200
        text(44,y,f'{i+1:02}',15,'B',teal)
        text(82,y,q,16,'B')
        y+=28
        for line in ans.splitlines():
            text(82,y,line,15,'B',teal);y+=22
        sql=re.sub(r'\b(select|from|where|group by|order by|limit|as|with|left join|on|and|filter|distinct)\b',lambda x:x[0].upper(),sql)
        sql=re.sub(r' (?=FROM |WHERE |GROUP BY |LEFT JOIN |ORDER BY |LIMIT |SELECT )','\n',sql)
        sql=sql.replace(' AS free, ',' AS free,\n').replace(' AS control, ',' AS control,\n')
        if i==11:
            sql="""WITH rates AS (
  SELECT experiment_group,
         count(p.order_id) / count(DISTINCT a.customer_id) AS freq
  FROM assignments a
  LEFT JOIN post p ON p.customer_id = a.customer_id AND p.band='Night'
  GROUP BY 1
)
SELECT max(freq) FILTER(experiment_group='free_delivery') AS free,
       max(freq) FILTER(experiment_group='control') AS control,
       100 * (free / control - 1) AS lift_pct
FROM rates;"""
        lines=[l for r in sql.splitlines() for l in textwrap.wrap(r,70,break_long_words=False,break_on_hyphens=False)]
        rect(44,y-4,532,17*len(lines)+17,'#F2F5F6')
        for line in lines:
            text(55,y+15,line,12,'Courier');y+=17
        y+=60 if i<9 else 44
        if i%3==2:
            print(i,y)
            c.showPage()
    c.save()

if __name__=='__main__':
    render('Report.pdf',10)
    render('Quick_Read.pdf',3)
    render('CFO.pdf',1)
