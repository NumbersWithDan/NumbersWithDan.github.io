"""Assemble the authored city curriculum and validate its recommendation graph."""
from pathlib import Path
import json
import runpy
import re

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'scripts/math-study'
AUTHOR = runpy.run_path(str(SOURCE / 'analysis_cities.py'))
GUIDE_AUTHOR = runpy.run_path(str(SOURCE / 'study_guides.py'))
ORDER = ['trailhead','cantor','topology','measure','networks','gasket','harbor','hilbert',
         'energy','laplacian','spectral','heat','diffusion','spaces','beyond','research','branches']


def curriculum():
    foundation = json.loads((SOURCE / 'foundation_cities.json').read_text(encoding='utf-8'))
    names = {'city-trailhead':'Proof & Computation Trailhead','city-topology':'Topology Crossroads',
             'city-measure':'Measure Port','city-hilbert':'Hilbert Workshop',
             'city-networks':'Network Works','city-gasket':'Gasket City'}
    for city in foundation:
        city['name'] = names[city['id']]
    next(g for c in foundation for g in c['goals'] if g['id']=='trailhead-proof')['task'] = 'Prove that a real-valued function on a connected finite graph with positive edge weights has zero energy Σedges cxy(u(x)−u(y))² exactly when it is constant. Give counterexamples when the graph is disconnected or a connecting edge has weight zero.'
    hilbert = next(c for c in foundation if c['id'] == 'city-hilbert')
    hilbert['goals'].insert(1, AUTHOR['G'](
        'hilbert-completeness', 'Prove the completeness needed by variational methods',
        'An L²-Cauchy sequence has an L² limit',
        'Completeness means every Cauchy sequence in the L² norm has a limit represented by a measurable function, modulo almost-everywhere equality.',
        'Choose a subsequence with ||fₙₖ₊₁−fₙₖ||₂≤2⁻ᵏ. The sum of absolute increments has finite L² norm by Minkowski and a limiting argument, so it is finite almost everywhere.',
        'Write the subsequence proof of L² completeness: construct a pointwise limit almost everywhere, control the tail in L², and return from the subsequence to the original Cauchy sequence. Name the integration theorem used.',
        'Your proof produces the limit function and norm convergence, rather than treating a pointwise limit as automatically L².',
        'Bound the partial sums of absolute increments, then use monotone convergence or Fatou on their squares.',
        'Minkowski bounds every partial sum by Σ2⁻ᵏ. Fatou yields an L² dominating sum; the tails have norm at most Σj≥k2⁻ʲ. The full Cauchy sequence then converges by a triangle inequality.',
        effort='3–5 focused hours', requires=['measure-lp','measure-integration']))
    for g in hilbert['goals']:
        if g['id'] in {'hilbert-projection','hilbert-riesz'}:
            g['requires'].append('hilbert-completeness')
    hilbert['goals'].append(AUTHOR['G'](
        'hilbert-forms', 'Pass from a closed form to its operator',
        'A variational problem supplies a resolvent',
        'A densely defined nonnegative symmetric form ℰ on L² is closed when its domain is complete in ||u||ℱ²=||u||²₂+ℰ(u). Its associated positive operator satisfies ℰ(u,v)=⟨Au,v⟩ on the operator domain.',
        'On ℓ² with weights n², the form domain is Σn²|uₙ|²<∞; the operator domain is Σn⁴|uₙ|²<∞. For α>0 the equation ℰ(u,v)+α⟨u,v⟩=⟨f,v⟩ has coordinate solution uₙ=fₙ/(n²+α).',
        'Prove completeness for this weighted form, solve its variational equation, and read the closed-form representation theorem. Explain where density, closedness and Riesz/Lax–Milgram are used; distinguish the form domain from D(A).',
        'You can derive the model resolvent and state a theorem that produces a self-adjoint operator from a closed form, rather than assuming every positive formula does so.',
        'Use the weighted sequence-space norm, then test coordinate vectors in the variational identity.',
        'Weighted ℓ² completeness gives closedness. The coercive form ℰ+α⟨·,·⟩ is an inner product; Riesz gives a unique weak solution. Coordinate testing identifies the bounded resolvent and its stronger operator-domain condition.',
        effort='4–6 focused hours', requires=['hilbert-riesz','hilbert-unbounded']))
    for c in foundation:
        c.pop('stage', None)
        c['region'] = 'groundwork' if c['id'] in {'city-trailhead','city-topology','city-measure','city-hilbert'} else 'construction'
        for g in c['goals']:
            if g['id'].startswith('hilbert-'):
                g['effort'] = '3–5 focused hours' if g['id'] != 'hilbert-forms' else g['effort']
            elif g['id'] in {'topology-contraction','measure-outer','measure-weak','measure-selfsimilar','gasket-addresses','gasket-pcf'}:
                g['effort'] = '2–4 focused hours'
    analysis = AUTHOR['cities']()
    energy = next(c for c in analysis if c['id'] == 'city-energy')
    energy['goals'].append(AUTHOR['G'](
        'energy-compactness', 'Prove the compact-embedding bridge',
        'Resistance control gives equicontinuity',
        'Arzelà–Ascoli: a uniformly bounded equicontinuous family on a compact metric space is relatively compact in the uniform norm. For the standard SG form, the resistance metric gives the compact gasket topology.',
        'A unit form-norm ball has |u(x)−u(y)|≤√R(x,y). With μ(K)=1, its mean is bounded by ||u||₂, and its sup norm is bounded by ||u||₂+√(diam_R K · ℰ(u)).',
        'Derive those two bounds, invoke Arzelà–Ascoli with all hypotheses, and conclude the form-domain embedding into L²(μ) is compact. State explicitly where compactness of the resistance topology and finite total mass are used.',
        'You connect energy bounds to a convergent subsequence and explain how this supports a compact resolvent later.',
        'Average |u(x)−u(y)| over y to control u(x) relative to its mean.',
        'Resistance oscillation bounds give a common modulus and a sup bound. Compactness yields a uniformly convergent subsequence; finite μ converts uniform into L² convergence. The theorem about the resistance topology is an explicit SG input.',
        effort='3–5 focused hours', requires=['energy-resistance','topology-functions','hilbert-forms']))
    spectral = next(c for c in analysis if c['id'] == 'city-spectral')
    spectral['goals'][0]['requires'].append('energy-compactness')
    laplacian = next(c for c in analysis if c['id'] == 'city-laplacian')
    goal = next(g for g in laplacian['goals'] if g['id'] == 'laplacian-boundary')
    goal['task'] += ' For continuum Dirichlet existence, derive ||u||²₂≤diam_R(K)ℰ(u) from a zero boundary value and use the Hilbert/Riesz variational argument. Distinguish this proof from the graph solves.'
    goal['solution'] += ' Zero-boundary resistance control gives coercivity; completeness of the form domain and Riesz then give the weak Dirichlet solution.'
    combined = {c['id']: c for c in foundation + analysis}
    cities = [combined['city-' + s] for s in ORDER]
    primers = {
        'city-topology': [
            ('Metric and open sets', 'A metric is a nonnegative distance, zero only for equal points, symmetric, and satisfying the triangle inequality. A set is open when each of its points contains a small metric ball inside it. Closed means its complement is open.'),
            ('Compact and connected', 'Compact means every open cover has a finite subcover. In metric spaces this agrees with sequential compactness. Connected means the space cannot be split into two disjoint nonempty relatively open pieces; it does not mean every pair is joined by a path.'),
            ('Continuity', 'A map is continuous when preimages of open sets are open; in metric spaces this agrees with the ε–δ definition. A continuous real function on a compact metric space is uniformly continuous and bounded.')],
        'city-measure': [
            ('σ-algebra and Borel sets', 'A σ-algebra contains the whole space and is closed under complements and countable unions. The Borel σ-algebra is generated by the open sets. A measure is nonnegative and countably additive on disjoint measurable sets, with μ(∅)=0.'),
            ('Measurable functions and integration', 'A real function is measurable when preimages of Borel sets are measurable. Integrate nonnegative simple functions by weighted set measures, then define the nonnegative integral by taking suprema of simple approximants. Signed integrals require control of positive and negative parts.'),
            ('Product probability input', 'An independent infinite sequence of symbols with prescribed probabilities has a product probability measure whose cylinder masses multiply. You may invoke the product-measure existence theorem for the address construction; record that theorem as an input rather than pretending cylinder weights alone prove existence.')],
        'city-hilbert': [
            ('Norms, Banach and Hilbert', 'A norm is positive definite, absolutely homogeneous and subadditive. A complete normed vector space is Banach; a complete inner-product space is Hilbert. The inner product induces its norm.'),
            ('Bounded versus unbounded operators', 'A linear map T is bounded when ||Tu||≤C||u|| on its whole specified domain space. For an unbounded operator, the dense domain is part of the definition; symmetry and self-adjointness are different conditions involving that domain.'),
            ('Inequalities used below', 'Cauchy–Schwarz bounds an inner product by the product of norms. Minkowski is the triangle inequality for Lp. Recall or prove these before using them in the L²-completeness argument.')],
        'city-networks': [
            ('Conductance and current', 'An undirected edge {x,y} has symmetric conductance cxy>0. The oriented current is Ixy=cxy(u(x)−u(y)). Its sign depends on orientation; energy is independent of orientation.'),
            ('Boundary convention', 'Choose a nonempty boundary meeting every connected component before solving a Dirichlet problem. Count each undirected edge once in E(u)=Σedges cxy(u(x)−u(y))²; this is uᵀLu for the positive graph matrix.')],
        'city-gasket': [
            ('The model', 'Let q₀=(0,0), q₁=(1,0), q₂=(1/2,√3/2), and Fᵢ(x)=(x+qᵢ)/2. The standard Sierpiński gasket K is the unique nonempty compact set K=F₀K∪F₁K∪F₂K. Its distinguished boundary is V₀={q₀,q₁,q₂}.'),
            ('Cells and vertex graphs', 'A word w of length m defines the cell FwK, where the leftmost map is composed outermost. Vₘ is the union of all FwV₀. Join the corners of each level-m cell and deduplicate shared vertices and edges; a scatter plot alone does not encode this graph.')],
        'city-energy': [
            ('From quadratic to bilinear energy', 'For a real quadratic energy, define ℰ(u,v)=[ℰ(u+v)−ℰ(u−v)]/4. This polarization is the bilinear form later paired with test functions. ℱ denotes the finite-energy domain; ℱ₀ denotes functions in ℱ vanishing on V₀.'),
            ('Our standard conventions', 'Unordered edges are counted once. Standard SG uses energy renormalization (5/3)ᵐ and uniform self-similar probability measure with cell masses 3⁻ᵐ. These are choices of analytic structure, not consequences of its picture alone.')],
        'city-diffusion': [
            ('Waiting times', 'A continuous-time chain at x waits an exponential time with rate rₓ: P(T>t)=exp(−rₓt). It then chooses a neighbor using transition probabilities. Holding times and neighbor choices both matter when comparing time scales.'),
            ('Density versus probability', 'A transition kernel Pₜ(x,dy) assigns probabilities. A heat kernel pₜ(x,y) is a density with respect to a specified measure μ(dy), when such a density exists. Kernel values are not themselves point probabilities in a nonatomic space.')]
    }
    for i,c in enumerate(cities):
        c['number'] = i + 1
        c['x'], c['y'] = ((i % 4)*26 + 11, (i // 4)*21 + 9) if i < 16 else (50,93)
        c['optional'] = c['id'] == 'city-branches'
        c['primer'] = [dict(term=term,text=text) for term,text in primers.get(c['id'],[])]
        for g in c['goals']:
            g['cityId'] = c['id']
            g['optional'] = c['optional'] or g.get('optional', False)
    old_names={c['id']:c['name'] for c in cities}
    GUIDE_AUTHOR['attach_guides'](cities)
    renamed={old_names[c['id']]:c['name'] for c in cities}
    def prose(value):
        for old,new in renamed.items():
            value=value.replace(old,new)
        value=re.sub(r'\bcities\b','topics',value,flags=re.I)
        value=re.sub(r'\bcity\b','topic',value,flags=re.I)
        return value
    for c in cities:
        for field in ['intro','outcome']:
            c[field]=prose(c[field])
        for g in c['goals']:
            for field in ['title','concept','definition','example','task','done','hint','solution']:
                g[field]=prose(g[field])
    goals = [g for c in cities for g in c['goals']]
    by_id = {g['id']:g for g in goals}
    assert len(by_id) == len(goals), 'Duplicate goal ID'
    for c in cities:
        assert all(x in combined for x in c['connections']), f'Unknown city connection: {c["id"]}'
    for g in goals:
        for needed in g['requires']:
            assert needed in by_id, f'Unknown prerequisite {needed} in {g["id"]}'
            assert g['optional'] or not by_id[needed]['optional'], f'Core depends on elective: {g["id"]}'
        if not g.get('legacyLesson'):
            assert all(g.get(k) for k in ['concept','definition','example','task','done','hint','solution','effort']), f'Incomplete lesson: {g["id"]}'
    # Stable topological order: suggestions follow the first available goal,
    # while focused-city recommendations can choose another available route.
    ordered, remaining = [], list(goals)
    while remaining:
        available = next((g for g in remaining if all(p in ordered for p in g['requires'])),None)
        assert available, 'Cycle in goal prerequisite graph'
        ordered.append(available['id'])
        remaining.remove(available)
    return dict(version=2, title='Fractal Research Roadmap', cities=cities,
                order=ordered, required=[id for id in ordered if not by_id[id]['optional']],
                legacyIds=['fractal-box-evidence','fractal-endpoint-covers','fractal-ifs-separation','fractal-reproduce-result','fractal-question-plan'])


def write_data():
    data = curriculum()
    target = ROOT / 'assets/data/math-study/fractal-curriculum.json'
    target.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    js = '''/* Generated by scripts/build_fractal_curriculum.py; edit authored sources. */
(function(root,factory){if(typeof module==='object'&&module.exports)module.exports=factory();else root.FractalCurriculum=factory();})(typeof globalThis!=='undefined'?globalThis:this,function(){return '''
    js += json.dumps(data,ensure_ascii=False,separators=(',',':')) + ';});\n'
    (ROOT / 'assets/js/fractal-curriculum.js').write_text(js,encoding='utf-8')
    return data


if __name__ == '__main__':
    data = write_data()
    print(f'Validated {len(data["cities"])} cities, {len(data["required"])} core goals, and {sum(len(c["goals"]) for c in data["cities"])-len(data["required"])} elective goals.')
