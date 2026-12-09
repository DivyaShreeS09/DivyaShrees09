import os,json,urllib.request,datetime,html
q='''{user(login:"DivyaShreeS09"){repositories(privacy:PUBLIC,ownerAffiliations:OWNER,isFork:false,first:100){totalCount nodes{stargazerCount} pageInfo{hasNextPage}} contributionsCollection{totalCommitContributions totalPullRequestContributions contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}'''
req=urllib.request.Request("https://api.github.com/graphql",data=json.dumps({"query":q}).encode(),headers={"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Content-Type":"application/json","User-Agent":"profile-dashboard"})
j=json.load(urllib.request.urlopen(req)); assert not j.get("errors"),j
u=j["data"]["user"]; c=u["contributionsCollection"]; cal=c["contributionCalendar"]; weeks=cal["weeks"]; days=[d for w in weeks for d in w["contributionDays"]]; run=best=0
for d in days:
 run=run+1 if d["contributionCount"] else 0
 best=max(best,run)
current=0
for d in reversed(days[:-1] if days[-1]["contributionCount"]==0 else days):
 if not d["contributionCount"]:break
 current+=1
repos=u["repositories"]; stars=sum(n["stargazerCount"] for n in repos["nodes"])
vals=[cal["totalContributions"],current,best,c["totalCommitContributions"],c["totalPullRequestContributions"],str(repos["totalCount"])+" · "+(str(stars) if not repos["pageInfo"]["hasNextPage"] else "—")]
s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 420" width="1200" height="420"><defs><linearGradient id="b" x1="0" y1="1" x2="1" y2="0"><stop stop-color="#050506"/><stop offset=".25" stop-color="#181819"/><stop offset=".46" stop-color="#101011"/><stop offset=".64" stop-color="#211E17"/><stop offset=".82" stop-color="#0A0A0B"/><stop offset="1" stop-color="#050506"/></linearGradient><linearGradient id="g" x2="1" y2="1"><stop stop-color="#89602D"/><stop offset=".3" stop-color="#FFE9B6"/><stop offset=".6" stop-color="#B78A46"/><stop offset="1" stop-color="#F8DDA0"/></linearGradient></defs><rect x="2" y="2" width="1196" height="416" rx="20" fill="url(#b)" stroke="url(#g)" stroke-width="1"/><g font-family="Segoe UI,Arial,sans-serif"><text x="30" y="40" fill="#E8C88B" font-size="20" letter-spacing="3">GITHUB ACTIVITY</text>']
for i,(label,val) in enumerate(zip(["CONTRIBUTIONS","CURRENT STREAK","LONGEST STREAK","COMMITS","PULL REQUESTS","REPOS · STARS"],vals)):
 x=26+i*192
 s.append(f'<rect x="{x}" y="60" width="180" height="104" rx="12" fill="#ffffff" fill-opacity=".07" stroke="#CBA052" stroke-opacity=".5"/><rect x="{x+14}" y="60" width="40" height="3" rx="1" fill="{["#E8C88B","#65D6B1","#D4AF37","#EDB47D","#8CBDF1","#E9A1C6"][i]}"/><text x="{x+14}" y="86" fill="#E5E2DC" font-size="13">{label}</text><text x="{x+14}" y="125" fill="#FFF4E8" font-size="32" font-weight="700">{val}</text><text x="{x+14}" y="148" fill="#E8C88B" font-size="12">{["past year","days","days","past year","past year","public"][i]}</text>')
s.append('<text x="30" y="192" fill="#FFF4E8" font-size="17">Contribution calendar</text>')
colors={"NONE":"#232326","FIRST_QUARTILE":"#514323","SECOND_QUARTILE":"#86603E","THIRD_QUARTILE":"#BC9350","FOURTH_QUARTILE":"#EFD49A"}
last=""
for i,w in enumerate(weeks):
 for d in w["contributionDays"]:
  dt=datetime.date.fromisoformat(d["date"]); x=30+i*21; y=210+((dt.weekday()+1)%7)*21
  s.append(f'<rect x="{x}" y="{y}" width="17" height="17" rx="3" fill="{colors[d["contributionLevel"]]}"><title>{dt}: {d["contributionCount"]}</title></rect>')
  month=dt.strftime("%b")
  if month!=last:
   s.append(f'<text x="{x}" y="374" fill="#C5C1B8" font-size="11">{month}</text>');last=month
for i in range(28):
 s.append(f'<circle cx="{12+i*137%1176}" cy="{8+i*71%400}" r="{1.5 if i%4==0 else .7}" fill="#FFE9B6"><animate attributeName="opacity" values=".1;.8;.1" dur="{3+i%5}s" repeatCount="indefinite"/></circle>')
s.append('<text x="1170" y="400" text-anchor="end" fill="#C5C1B8" font-size="11">GitHub data · '+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")+'</text></g></svg>')
os.makedirs("dist",exist_ok=True)
open("dist/activity.svg","w").write("".join(s))
hero=open("assets/portfolio/hero.svg").read()
import re
hero=re.sub(r'(<text x="740" y="300"[^>]*>)[^<]*(</text>)',lambda m:m[1]+str(repos["totalCount"])+m[2],hero)
open("dist/hero.svg","w").write(hero)
