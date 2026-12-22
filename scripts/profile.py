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
GROUPS=[('Languages','Java Kotlin Python TypeScript JavaScript C++ C Go Rust'.split()),('Frameworks',['Spring Boot','Spring MVC','Spring Data JPA','Spring Security','React','Vue','Node.js','FastAPI','Django']),('Data & Messaging',['PostgreSQL','Hibernate','Liquibase','H2','Redis','MySQL','Kafka']),('API & Libraries',['Swagger / OpenAPI','JWT','Jackson','MapStruct','Lombok']),('Testing & Quality',['JUnit','Mockito','Testcontainers','JaCoCo','Checkstyle']),('Build & Infrastructure',['Maven','Gradle','Docker','GitHub Actions'])]
DEV={'Java':'java/java-original','Kotlin':'kotlin/kotlin-original','Python':'python/python-original','C++':'cplusplus/cplusplus-original','C':'c/c-original','JavaScript':'javascript/javascript-original','TypeScript':'typescript/typescript-original','PostgreSQL':'postgresql/postgresql-original','Hibernate':'hibernate/hibernate-original','Gradle':'gradle/gradle-original','Maven':'maven/maven-original','Docker':'docker/docker-original','JUnit':'junit/junit-original','Spring Boot':'spring/spring-original','GitHub Actions':'githubactions/githubactions-original','Redis':'redis/redis-original','MySQL':'mysql/mysql-original','React':'react/react-original','Vue':'vuejs/vuejs-original','Node.js':'nodejs/nodejs-original','Go':'go/go-original','Rust':'rust/rust-original','FastAPI':'fastapi/fastapi-original','Django':'django/django-plain'}
def logo(slug,name,x,y,fetch=True):
    urls=[]
    if name in DEV: urls.append('https://cdn.jsdelivr.net/gh/devicons/devicon@v2.17.0/icons/'+DEV[name]+'.svg')
    if slug: urls.append('https://cdn.simpleicons.org/'+slug+'/A9C7F5')
    if fetch:
        for url in urls:
            try:
                raw=get(url,False)
                if b'<svg' in raw:return f'<image x="{x}" y="{y}" width="28" height="28" href="data:image/svg+xml;base64,{base64.b64encode(raw).decode()}"/>'
            except Exception as e: print('Icon fallback',name,str(e))
    # Neutral library symbol rather than misleading brand initials.
    return f'<g transform="translate({x} {y})" fill="none" stroke="#9ab4e8" stroke-width="1.7" stroke-linejoin="round"><path d="M14 3 25 9 14 15 3 9Z M3 9V20L14 26 25 20V9 M14 15V26"/></g>'
def render(counts,langs,fetch=True):
    OUT.mkdir(parents=True,exist_ok=True)
    slugs={n:s for n,s,p in RULES}
    names=sorted((n for n in counts if counts[n]>=2),key=lambda n:(-counts[n],n.casefold()))[:12]
    h=12+158*max(1,math.ceil(len(names)/6))
    s=f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{h}" viewBox="0 0 900 {h}"><g font-family="Arial,sans-serif">'
    palette=['#ff963c','#ed55d8','#a77aff','#45ed91','#43c9ff','#a2ed49']
    for i,name in enumerate(names):
        row=i//6; col=i%6; k=min(6,len(names)-row*6); x=450+(col-(k-1)/2)*145; y=6+row*158
        c=palette[i%6]; level=round(78*counts[name]/max(counts[n] for n in names)); top=106-level
        s+=f'<g transform="translate({x-48} {y})"><defs><linearGradient id="g{i}" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{c}" stop-opacity=".36"/><stop offset="1" stop-color="{c}" stop-opacity=".85"/></linearGradient></defs>'
        s+=f'<path d="M16 20H80V26H86V110H80V116H16V110H10V26H16Z" fill="#101329" stroke="{c}" stroke-width="2"/><path d="M16 28H80V108H16Z" fill="{c}" opacity=".07"/><path d="M18 {top}H78V108H18Z" fill="url(#g{i})"/><path d="M18 {top}H78" stroke="{c}" stroke-width="3"/>'
        for bx,by in [(23,35),(71,44),(25,91),(66,98),(35,101),(72,76)]:
            if by>=top:s+=f'<rect x="{bx}" y="{by}" width="3" height="3" fill="{c}" opacity=".85"/>'
        s+=f'<path d="M22 30V65H19V30Z M74 72H77V100H74Z" fill="#d9e8ff" opacity=".5"/><path d="M28 4H68V9H78V15H88V27H8V15H18V9H28Z M8 110H88V122H78V128H18V122H8Z" fill="#242e4b" stroke="#65749b" stroke-width="2"/><path d="M15 17H81V21H15Z M15 116H81V120H15Z" fill="{c}"/><path d="M35 9H61V13H35Z" fill="{c}"/><path d="M12 25H84 M12 124H84" stroke="#080b18" stroke-width="3"/>'
        s+=f'<g transform="translate(26 46) scale(1.57)">'+logo(slugs.get(name,''),name,0,0,fetch)+'</g>'
        s+=txt(48,146,name,13,'#cbd5e1','text-anchor="middle" font-weight="bold"')+'</g>'
    if not names:s+=txt(450,48,'No recurring technologies found',14,'#9aaac3','text-anchor="middle"')
    (OUT/'stack.svg').write_text(s+'</g></svg>')
if __name__=='__main__':render(*scan())
