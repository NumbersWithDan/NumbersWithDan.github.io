"""Verify static notebook structure and independently recompute numerical claims.

Use a Python environment containing scipy for numerical checks. Source PDFs are
not required to rerun these checks. Textbook section/page cross-references live
in catalog.json; substantive review notes are in scripts/STATS_NOTES.md.
"""
from html.parser import HTMLParser
from pathlib import Path
import json
import math
import re
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'academics/statistics/_content'
CATALOG = json.loads((SOURCE / 'catalog.json').read_text(encoding='utf-8'))


class Document(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.links = []
        self.tags = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append(tag)
        if 'id' in a:
            self.ids.append(a['id'])
        for name in ('href', 'src'):
            if name in a:
                self.links.append(a[name])


def structure():
    pages = [ROOT / 'academics/statistics.html'] + [
        ROOT / 'academics/statistics' / (m['slug'] + '.html') for m in CATALOG['modules']]
    parsed = {p.resolve(): Document(p.read_text(encoding='utf-8')) for p in pages}
    total_math = 0
    for p, doc in parsed.items():
        assert len(doc.ids) == len(set(doc.ids)), f'Duplicate ID: {p}'
        assert 'main' in doc.tags and 'h1' in doc.tags, p
        text = p.read_text(encoding='utf-8')
        # These are public, topic-based notes; private course provenance belongs
        # in maintenance records rather than generated pages or reading trails.
        class_specific = r'\b(?:MATH[_ ]50[12]|TAMUC|Hasan|Week\s+\d|homework|lectures?|courses?|Stats I(?:I)?)\b'
        assert not re.search(class_specific, text, re.I), f'Class-specific reference: {p}'
        def delimiters(s):
            return len(re.findall(r'(?<!\\)' + re.escape(s), text))
        assert delimiters(r'\(') == delimiters(r'\)'), f'Inline math: {p}'
        assert delimiters(r'\[') == delimiters(r'\]'), f'Display math: {p}'
        total_math += delimiters(r'\(') + delimiters(r'\[')
        for display in re.finditer(r'(?<!\\)\\\[(.*?)\\\]', text, re.S):
            assert not re.search(r'(?<!\\)\\[()]', display[1]), f'Inline delimiter inside display math: {p}'
        # Unknown tags often expose an unescaped inequality in a TeX span.
        standard = {'html','head','meta','title','link','script','body','a','div','header','h1','h2','h3','h4','p','nav','ul','ol','li','main','article','section','aside','span','strong','em','pre','code','details','summary','label','input','button','footer','br','figure','svg','path','line','text','circle','rect','polygon','figcaption'}
        assert set(doc.tags) <= standard, (p, set(doc.tags) - standard)
        for link in doc.links:
            u = urlsplit(link)
            if u.scheme or u.netloc:
                continue
            target = (p.parent / unquote(u.path)).resolve() if u.path else p
            assert target.exists(), f'Missing link {p}: {link}'
            if u.fragment and target.suffix == '.html':
                target_doc = parsed.get(target) or Document(target.read_text(encoding='utf-8'))
                assert unquote(u.fragment) in target_doc.ids, f'Missing anchor {p}: {link}'
    assert len(CATALOG['modules']) == 34
    for m in CATALOG['modules'][:31]:
        assert any('7th ed.' in s for s in m['sources']), m['slug']
    print(f'Structure: {len(pages)} pages; links/anchors, unique IDs, and {total_math} math spans checked.')


def numbers():
    import numpy as np
    from scipy import integrate, special, stats
    checks = 0

    def close(actual, expected, tol=1e-8):
        nonlocal checks
        assert np.allclose(actual, expected, rtol=0, atol=tol), (actual, expected)
        checks += 1

    def claim(slug, literal, actual, expected, tol):
        assert literal in (SOURCE / (slug + '.html')).read_text(encoding='utf-8'), (slug, literal)
        close(actual, expected, tol)

    # Discrete masses, nonlinear expectations, and transformed variance.
    weights = np.array([5,3,1,5,9]) / 23
    values = np.arange(-2,3)
    close(weights.sum(),1)
    close((values**2*weights).sum(),64/23)
    close((values**4*weights).sum()-(64/23)**2,1240/529)
    close(stats.hypergeom.pmf([0,1,2],7,2,3),[2/7,4/7,1/7])
    close(stats.binom.pmf(2,4,.3),.2646)
    close(stats.binom.sf(1,4,.3),.3483)
    close(stats.geom.sf(2,.02),.9604)
    close(stats.binom.cdf(3,400,.005),.8575767,1e-7)
    close(stats.poisson.cdf(3,2),.8571235,1e-7)
    # Continuous normalization and moments.
    close(integrate.quad(lambda x:x*x/3,-1,2)[0],1)
    close(integrate.quad(lambda x:20000/x**2,100,np.inf)[0],200)
    close(integrate.quad(lambda x:6*x*(1-x),0,.4)[0],.352)
    close(integrate.quad(lambda x:(3/64)*x**3,0,4)[0],3)
    close(integrate.quad(lambda x:(3/64)*x**4,0,4)[0]-9,.6)
    close(stats.norm.cdf(834,800,40)-stats.norm.cdf(778,800,40),.511178,1e-6)
    close(stats.gamma.expect(lambda x:1/x,args=(3,),scale=2),.25)
    # Joint triangular law and conditional moments.
    close(integrate.dblquad(lambda x,y:2,0,1,lambda y:0,lambda y:y)[0],1)
    close(integrate.dblquad(lambda x,y:2*x*y,0,1,lambda y:0,lambda y:y)[0],.25)
    close(.25-(1/3)*(2/3),1/36)
    close(10*(1/8)*(7/8)+90/192,1.5625)
    close(stats.betabinom.mean(10,2,3),4)
    close(stats.betabinom.var(10,2,3),6)
    # Transformation densities and moment checks, including singular endpoints.
    density = lambda u: 2/(9*math.sqrt(u)) if u<1 else (1+1/math.sqrt(u))/9
    close(integrate.quad(density,0,1)[0]+integrate.quad(density,1,4)[0],1)
    close(integrate.quad(lambda u:u*density(u),0,1)[0]+integrate.quad(lambda u:u*density(u),1,4)[0],
          integrate.quad(lambda x:x*x*2*(x+1)/9,-1,2)[0])
    close(integrate.quad(lambda u:2*(-1-math.log(u)+u),0,1)[0],1)
    close(integrate.quad(lambda u:2*u*(-1-math.log(u)+u),0,1)[0],1/6)
    # Joint rank density is a lecture topic, not only extremes.
    close(integrate.dblquad(lambda u,v:120*u*(v-u)*(1-v),0,1,lambda v:0,lambda v:v)[0],1)
    close(stats.beta.var(3,3),1/28)
    close(stats.t.cdf(2,5)-stats.t.cdf(-2,5),.8980605,1e-7)
    close(stats.f.ppf(.05,9,5)*stats.f.ppf(.95,5,9),1)
    close(stats.norm.sf((30-28)/(5/math.sqrt(40))),.005706018,1e-9)
    # The c4 correction follows a half-moment of the chi-square density.
    for n in [2,3,7,20]:
        c4=math.sqrt(2/(n-1))*math.exp(special.gammaln(n/2)-special.gammaln((n-1)/2))
        close(stats.chi2.expect(lambda q:math.sqrt(q/(n-1)),args=(n-1,)),c4)
        close((1-c4**2)+(c4-1)**2,2*(1-c4))
    # Exact interval endpoints, independently recomputed from original raw inputs.
    sample=np.array([9.54,9.61,9.32,9.48,9.70,9.26])
    v=sample.var(ddof=1)
    claim('24-scale-intervals','.02855',v,.02855,1e-12)
    interval=5*v/stats.chi2.ppf([.95,.05],5)
    claim('24-scale-intervals','.0128946,.1246207',interval,[.0128946,.1246207],5e-8)
    claim('24-scale-intervals','.113555,.353017',np.sqrt(interval),[.113555,.353017],5e-7)
    claim('24-scale-intervals','2.55676,11.86414',66.78/stats.chi2.ppf([.975,.025],14),[2.55676,11.86414],5e-6)
    claim('23-mean-intervals','9.73841,10.26159',
          10+np.array([-1,1])*stats.t.ppf(.975,6)*math.sqrt(.08/7),[9.73841,10.26159],5e-6)
    pooled=(13*1.5+15*1.8)/28
    claim('23-mean-intervals','-3.30319,-.69681',
          -2+np.array([-1,1])*stats.t.ppf(.995,28)*math.sqrt(pooled*(1/14+1/16)),[-3.30319,-.69681],5e-6)
    close(math.ceil(stats.norm.ppf(.95)**2*.24/.04**2),406)
    close(math.ceil(stats.norm.ppf(.95)**2*.25/.04**2),423)
    claim('review','3.42393,8.57607',6+np.array([-1,1])*stats.norm.ppf(.98)*math.sqrt(64/75+36/50),[3.42393,8.57607],5e-6)
    # Test errors, p-values, power, and likelihood-ratio identities.
    claim('29-mean-tests','.00334027',2*stats.t.cdf((7.025-7.08)/(.044/math.sqrt(10)),9),.00334027,5e-9)
    # Verify the reported SD's rounding from the original calibration data;
    # the public example deliberately needs only the reported summary.
    raw=np.array([7.07,7,7.10,6.97,7,7.03,7.01,7.01,6.98,7.08])
    close(raw.std(ddof=1),.0440328,5e-8)
    close(stats.binom.cdf(18,20,.8),.930825,5e-7)
    close(stats.binom.sf(18,20,.6),.00052405,5e-9)
    close(2*stats.norm.cdf(-.2/(.5/math.sqrt(50))),.00467773,5e-9)
    close(stats.chi2.ppf(.95,1),stats.norm.ppf(.975)**2)
    close((.05**(1/3))**2,.135721,5e-7)
    x=np.array([1.2,2.3,2.1,3.4,1.8]);n=len(x);mu0=2
    rss=((x-x.mean())**2).sum()
    t=(x.mean()-mu0)/(x.std(ddof=1)/math.sqrt(n))
    close((rss/(rss+n*(x.mean()-mu0)**2))**(n/2),(1+t*t/(n-1))**(-n/2))
    # All scale/variance interval inversions preserve the requested exact coverage.
    for df in [4,5,14,28]:
        lo,hi=stats.chi2.ppf([.025,.975],df)
        close(stats.chi2.cdf(hi,df)-stats.chi2.cdf(lo,df),.95)
    print(f'Mathematics: {checks} independent numerical/integral checks passed.')


if __name__ == '__main__':
    structure()
    numbers()
