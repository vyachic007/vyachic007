import os,json,urllib.request,urllib.parse,base64,re,math,html,collections,pathlib,time
OWNER=os.environ.get('GH_OWNER','vyachic007')
TOKEN=os.environ.get('GH_TOKEN','')
OUT=pathlib.Path('assets/generated')
# Detection catalog, not a list of claimed skills. Only matched evidence is displayed.
RULES=[('Java','java',r'\.java$'),('Kotlin','kotlin',r'\.kt$'),('Python','python',r'\.py$'),('TypeScript','typescript',r'\.tsx?$'),('JavaScript','javascript',r'\.jsx?$'),('C++','cplusplus',r'\.(cpp|hpp|cc)$'),('C','c',r'\.c$'),('Go','go',r'\.go$'),('Rust','rust',r'\.rs$'),('Spring Boot','springboot',r'spring-boot'),('Spring Security','springsecurity',r'spring-security'),('Spring Data JPA','spring',r'spring-(?:boot-starter-data-jpa|data-jpa)'),('Spring MVC','spring',r'spring-webmvc|spring-boot-starter-web\b'),('PostgreSQL','postgresql',r'postgresql|image:\s*postgres\b'),('Hibernate','hibernate',r'hibernate-core'),('Liquibase','liquibase',r'liquibase'),('H2','h2database',r'<artifactId>h2</artifactId>|com\.h2database'),('Swagger / OpenAPI','swagger',r'springdoc-openapi|swagger-'),('JWT','jsonwebtokens',r'jjwt|java-jwt|jsonwebtoken'),('Jackson','',r'jackson-'),('JUnit','junit5',r'junit'),('Mockito','',r'mockito'),('Testcontainers','testcontainers',r'testcontainers'),('JaCoCo','',r'jacoco'),('Maven','apachemaven',r'(^|/)pom\.xml$'),('Gradle','gradle',r'(^|/)build\.gradle(?:\.kts)?$'),('Docker','docker',r'(^|/)Dockerfile(?:\..*)?$|(^|/)(?:docker-)?compose\.ya?ml$'),('Checkstyle','',r'checkstyle'),('MapStruct','',r'mapstruct'),('Lombok','',r'lombok'),('Kafka','apachekafka',r'spring-kafka|kafka-clients'),('React','react',r'"react"\s*:'),('Vue','vuedotjs',r'"vue"\s*:'),('Node.js','nodedotjs',r'(^|/)package\.json$'),('Redis','redis',r'jedis|lettuce-core|spring-boot-starter-data-redis'),('MySQL','mysql',r'mysql-connector'),('FastAPI','fastapi',r'\bfastapi\b'),('Django','django',r'\bdjango\b'),('GitHub Actions','githubactions',r'^\.github/workflows/.*\.ya?ml$')]
COLORS={'Java':'#b07219','TypeScript':'#3178c6','JavaScript':'#f1e05a','C++':'#f34b7d','HTML':'#e34c26','Python':'#3572a5','CSS':'#563d7c','Kotlin':'#A97BFF','C':'#a8b9cc','Go':'#00ADD8','Rust':'#dea584'}
def get(url,auth=True):
    headers={'User-Agent':'dynamic-github-profile','Accept':'application/vnd.github+json'}
    if auth and TOKEN: headers['Authorization']='Bearer '+TOKEN
    with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=30) as r:return r.read()
def api(path):return json.loads(get('https://api.github.com'+path))
def esc(s):return html.escape(str(s),quote=True)
def scan():
    counts=collections.Counter(); langs=collections.Counter(); page=1
    while True:
        repos=api(f'/users/{OWNER}/repos?type=owner&per_page=100&page={page}')
        for r in repos:
            if r['fork'] or r['archived'] or r['name']==OWNER or r.get('size',0)==0:continue
            root='/repos/'+r['full_name']; langs.update(api(root+'/languages'))
            tree=api(root+'/git/trees/'+urllib.parse.quote(r['default_branch'],safe='')+'?recursive=1')
            if tree.get('truncated'): print('Truncated tree:',r['name'])
            paths=[x['path'] for x in tree['tree'] if x['type']=='blob' and not re.search(r'(^|/)(node_modules|vendor|target|build|dist|\.gradle)/',x['path'])]
            evidence='\n'.join(paths)
            for p in paths:
                if not re.search(r'(^|/)(pom\.xml|build\.gradle(?:\.kts)?|package\.json|requirements[^/]*\.txt|pyproject\.toml|(?:docker-)?compose\.ya?ml)$',p):continue
                obj=api(root+'/contents/'+urllib.parse.quote(p,safe='/'))
                if obj.get('encoding')=='base64':evidence+='\n'+base64.b64decode(obj['content']).decode('utf8','replace')
            for name,slug,pattern in RULES:
                if re.search(pattern,evidence,re.I|re.M):counts[name]+=1
        if len(repos)<100:break
        page+=1
    return counts,langs

def start(h):return f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{h}" viewBox="0 0 900 {h}"><defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#111c32"/><stop offset="1" stop-color="#191429"/></linearGradient></defs><rect x="1" y="1" width="898" height="{h-2}" rx="20" fill="url(#bg)" stroke="#354363"/><g font-family="Arial,sans-serif" fill="#e6edf7">'
def txt(x,y,s,size=14,fill='#e6edf7',extra=''):return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{esc(s)}</text>'
def logo(slug,name,x,y,fetch=True):
    if slug and fetch:
        try:
            raw=get('https://cdn.simpleicons.org/'+slug,False)
            if b'<svg' in raw:return f'<image x="{x}" y="{y}" width="34" height="34" href="data:image/svg+xml;base64,{base64.b64encode(raw).decode()}"/>'
        except Exception as e: print('Icon fallback',slug,str(e))
    return f'<rect x="{x}" y="{y}" width="34" height="34" rx="8" fill="#394b72"/>'+txt(x+17,y+23,name[:2].upper(),13,'#fff','text-anchor="middle" font-weight="bold"')
def render(counts,langs,fetch=True):
    OUT.mkdir(parents=True,exist_ok=True)
    slugs={n:s for n,s,p in RULES}; items=sorted(counts.items(),key=lambda x:(-x[1],x[0]))
    h=72+76*max(1,math.ceil(len(items)/4)); s=start(h)+txt(24,30,'DETECTED TECHNOLOGIES',13,'#9fb5f5','letter-spacing="2" font-weight="bold"')
    for i,(name,n) in enumerate(items):
        x=24+i%4*214;y=48+i//4*76
        s+=f'<rect x="{x}" y="{y}" width="204" height="66" rx="12" fill="#101827" stroke="#34415b"/>'+logo(slugs[name],name,x+10,y+16,fetch)+txt(x+53,y+26,name,12,'#e6edf7','font-weight="bold"')+txt(x+53,y+45,f'{n} repo'+('s' if n!=1 else ''),11,'#91a3c4')
    (OUT/'stack.svg').write_text(s+'</g></svg>')
    total=sum(langs.values()); data=langs.most_common(); top=data[:8]; rest=sum(v for _,v in data[8:]); top+= [('Other',rest)] if rest else []
    h=max(300,65+len(top)*28); s=start(h); cy=h/2; r=91; circ=2*math.pi*r; offset=0
    s+=f'<circle cx="180" cy="{cy}" r="{r}" fill="none" stroke="#28344c" stroke-width="24"/>'
    for i,(name,v) in enumerate(top):
        pct=v/total if total else 0;c=COLORS.get(name,['#a78bfa','#38bdf8','#fbbf24','#34d399','#f472b6'][i%5]); length=pct*circ
        s+=f'<circle cx="180" cy="{cy}" r="{r}" fill="none" stroke="{c}" stroke-width="24" stroke-dasharray="{length} {circ-length}" stroke-dashoffset="{-offset}" transform="rotate(-90 180 {cy})"/>';offset+=length
        y=43+i*28;s+=f'<circle cx="350" cy="{y-4}" r="5" fill="{c}"/>'+txt(366,y,name,14)+txt(870,y,f'{pct*100:.2f}%',14,'#b9c9e6','text-anchor="end"')
    if top:s+=txt(180,cy-3,f'{top[0][1]/total*100:.1f}%',29,'#e6edf7','text-anchor="middle" font-weight="bold"')+txt(180,cy+22,top[0][0],14,'#9fb5f5','text-anchor="middle"')
    (OUT/'languages.svg').write_text(s+'</g></svg>')
if __name__=='__main__':render(*scan())
