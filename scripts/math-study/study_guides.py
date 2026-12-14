"""Resource-first self-study plans. IDs stay stable for saved progress/deep links."""


def R(title, author, url, kind, access):
    return dict(title=title, author=author, url=url, kind=kind, access=access)


RESOURCES = {
    'cummings-proof': R('Proofs: A Long-Form Mathematics Textbook', 'Jay Cummings', 'https://longformmath.com/proofs-book/', 'Physical textbook', 'Your physical copy · author companion site, selected solutions and lectures'),
    'cummings-analysis': R('Real Analysis: A Long-Form Mathematics Textbook', 'Jay Cummings', 'https://longformmath.com/real-analysis-book/', 'Physical textbook', 'Your physical copy · author companion site and selected supporting material'),
    'proof': R('Book of Proof, third edition', 'Richard Hammack', 'https://richardhammack.github.io/BookOfProof/index.html', 'Textbook', 'Free author PDF and individual chapters'),
    'linear': R('Linear Algebra Done Right, fourth edition', 'Sheldon Axler', 'https://linear.axler.net/', 'Textbook', 'Free author PDF and accessible HTML'),
    'linear-video': R('Linear Algebra Done Right: accompanying videos', 'Sheldon Axler', 'https://linear.axler.net/LADRvideos.html', 'Video lectures', 'Free; choose the fourth-edition collection'),
    'analysis-review': R('Supplement for Measure, Integration & Real Analysis', 'Sheldon Axler', 'https://measure.axler.net/SupplementMIRA.pdf', 'Review notes', 'Free author PDF'),
    'mira': R('Measure, Integration & Real Analysis', 'Sheldon Axler', 'https://measure.axler.net/MIRA.pdf', 'Textbook', 'Free open-access author PDF'),
    'topology': R('18.901 Introduction to Topology', 'James Munkres · MIT OpenCourseWare', 'https://ocw.mit.edu/courses/18-901-introduction-to-topology-fall-2004/', 'Course materials', 'Free archived readings, selected supplementary notes, and problem sets; not a complete video course'),
    'networks': R('Random Walks and Electric Networks', 'Peter G. Doyle & J. Laurie Snell', 'https://math.dartmouth.edu/~doyle/docs/walks/walks.pdf', 'Textbook / author notes', 'Free author-hosted PDF'),
    'kigami-intro': R('Analysis on Fractals: introductory author draft', 'Jun Kigami', 'https://www-an.acs.i.kyoto-u.ac.jp/~kigami/AOF.pdf', 'Author notes', 'Free partial draft: Chapters 1–2 and the beginning of Chapter 3; later contents entries are not included'),
    'kigami': R('Analysis on Fractals', 'Jun Kigami', 'https://www.cambridge.org/core/books/analysis-on-fractals/1F169AC8661D831777E2F2869BCE8DF3', 'Textbook', 'Full book: purchase or library access; introductory draft linked separately'),
    'rutar': R('Fractal Geometry and Dynamical Systems', 'Alex Rutar', 'https://rutar.org/teaching/fractal-geometry-and-dynamics/fgd-notes.pdf?v=2026-02-16', 'Lecture notes', 'Free author PDF; incomplete course notes, but the assigned Chapter 2 sections are present'),
    'falconer': R('Fractal Geometry: Mathematical Foundations and Applications, third edition', 'Kenneth Falconer', 'https://www.wiley.com/en-us/fractal-geometry-mathematical-foundations-and-applications-3rd-edition-p-9781119942399', 'Textbook', 'Full book: purchase or library access'),
    'strichartz': R('Differential Equations on Fractals: A Tutorial', 'Robert S. Strichartz', 'https://press.princeton.edu/books/ebook/9780691186832/differential-equations-on-fractals-pdf', 'Textbook', 'Full book: purchase or library access'),
    'dirichlet': R('A Short Introduction to Dirichlet Spaces', 'Fabrice Baudoin', 'https://fabricebaudoin.blog/wp-content/uploads/2025/01/dirichlet.pdf', 'Mini-course lecture notes', 'Free author PDF · 2025 NYU Abu Dhabi mini-course'),
    'barlow': R('Diffusions on Fractals', 'Martin T. Barlow', 'https://personal.math.ubc.ca/~barlow/preprints/stfr.pdf', 'Lecture notes', 'Free author PDF; advanced sections need the earlier measure and operator topics'),
    'sg-calculus': R('Calculus on the Sierpiński gasket: background formulas', 'Cornell undergraduate research materials', 'https://pi.math.cornell.edu/~ektuley/mono2c.html', 'Worked online reference', 'Free archived web material; a supplement rather than a full textbook'),
    'spaces': R('Function Spaces on Fractals', 'Robert S. Strichartz', 'https://www.sciencedirect.com/science/article/pii/S0022123602000356', 'Research article', 'Publisher abstract; full text may require library access'),
    'conformal': R('Conformal Energy, Conformal Laplacian, and Energy Measures on the Sierpiński Gasket', 'Jonas Azzam, Michael A. Hall & Robert S. Strichartz', 'https://pi.math.cornell.edu/~mhall/conformallaplacian.pdf', 'Research paper', 'Free author-hosted PDF; start with the specified small target'),
    'levy': R('On the Revolving Structure of the Lévy Dragon and Its Linear Transforms', 'Gonzalez-Carriedo, Kawamura, Leung & Prokaj', 'https://arxiv.org/html/2606.05565v1', 'Research preprint', 'Free HTML and PDF · version 1'),
    'research-advice': R('Career Advice', 'Terence Tao', 'https://terrytao.wordpress.com/career-advice/', 'Research guidance', 'Free author essays; advice rather than a technical course'),
    'writing': R('On Writing', 'Terence Tao', 'https://terrytao.wordpress.com/advice-on-writing-papers/', 'Writing guidance', 'Free author essays'),
    'scipy': R('Linear Algebra: scipy.linalg', 'SciPy documentation', 'https://docs.scipy.org/doc/scipy/tutorial/linalg.html', 'Computational tutorial', 'Free official documentation'),
    'lean': R('Mathematics in Lean', 'Lean community', 'https://leanprover-community.github.io/mathematics_in_lean/', 'Interactive online text', 'Free text and companion Lean files'),
    'complex': R('18.112 Functions of a Complex Variable', 'Sigurdur Helgason · MIT OpenCourseWare', 'https://ocw.mit.edu/courses/18-112-functions-of-a-complex-variable-fall-2008/download/', 'Lecture notes and course materials', 'Free archived notes, problems, and solutions'),
}


# Each entry is a bounded reading assignment, not a requirement to finish a book.
def U(resource, scope, outcomes):
    return dict(resource=resource, scope=scope, outcomes=outcomes.split())


GUIDES = {
 'city-trailhead': dict(name='Proofs, Linear Algebra & Numerical Methods', primary='proof', overview='Refresh only the undergraduate tools you need. Start with proof language, then use the other resources for limits, linear algebra, and numerical accuracy.', units=[
   U('proof','Chapters 2 and 4–6: quantifiers, direct proof, contrapositive and contradiction; use Chapter 10 for induction if needed.','trailhead-proof'),
   U('mira','Section 2E: pointwise and uniform convergence. Use the undergraduate supplement for suprema and basic limits if needed.','trailhead-limits'),
   U('linear','The sections on inner products, positive operators, and the finite-dimensional spectral theorem. Match by heading in the fourth edition.','trailhead-linear'),
   U('scipy','The linear-system and eigenvalue examples; learn to check residuals and distinguish floating-point evidence from exact identities.','trailhead-numerics')], extras=['linear-video','analysis-review']),
 'city-cantor': dict(name='Self-Similarity & Fractal Dimension', primary='rutar', overview='Use the Cantor set and the Sierpiński gasket as examples while learning covers, dimension, and iterated function systems. If measure terminology is unfamiliar, use the Measure Theory topic alongside this reading.', units=[
   U('rutar','§2.1 for IFS and attractors, then §2.4 for box dimension. Continue with §§2.2–2.3 for Hausdorff dimension and mass distribution, and §2.6 for separated self-similar sets.','fractal-box-evidence fractal-endpoint-covers fractal-ifs-separation geometry-mass'),
   U('dirichlet','Introduction and §3.3: identify the geometric space, reference measure, and energy as separate inputs for intrinsic analysis.','geometry-comparison')], extras=['falconer','kigami-intro','levy']),
 'city-topology': dict(name='Metric Spaces & Topology', primary='mira', overview='Learn metric completeness, compactness, and function-space convergence at the level used in limiting constructions. General topology is useful context, not an entire course to finish here.', units=[
   U('mira','§6A: open and closed sets, continuity, Cauchy sequences and completeness; §6C for complete function-space norms.','topology-metric topology-functions'),
   U('topology','Follow the course readings/calendar for metric spaces and compactness, and the week-7 supplementary notes on connected and compact spaces. The downloadable notes are selective.','topology-compact'),
   U('kigami-intro','§1.1: the contraction-mapping theorem and its use on nonempty compact sets.','topology-contraction')], extras=['analysis-review']),
 'city-measure': dict(name='Measure Theory & Integration', primary='mira', overview='Build a usable measure-theory foundation, then specialize it to self-similar probability measures. Focus on the sections below rather than the whole text.', units=[
   U('mira','§§2A–2D: outer measure, measurable spaces/functions, measures, Lebesgue measure and null sets.','measure-outer'),
   U('mira','§§3A–3B: integration and the hypotheses for monotone and dominated convergence.','measure-integration'),
   U('mira','§§7A–7B: Lp norms, equivalence classes, and completeness.','measure-lp'),
   U('kigami-intro','§1.4: self-similar measures. Study convergence by testing continuous functions and the address-space probability construction; use MIRA Chapter 5 for product-measure background.','measure-weak measure-selfsimilar')], extras=['analysis-review']),
 'city-networks': dict(name='Electrical Networks & Discrete Harmonic Functions', primary='networks', overview='Study finite networks first: voltages, currents, harmonicity, energy, and effective resistance. These are the concrete models behind the limiting theory.', units=[
   U('networks','Section 1: finite random walks, electric networks, harmonic functions, and the energy/resistance interpretation.','network-conductance network-harmonic network-resistance'),
   U('kigami-intro','§2.1: finite-set Dirichlet forms, harmonic extension, and eliminating interior variables. Translate this into a block-matrix Schur complement.','network-schur')], extras=['scipy']),
 'city-gasket': dict(name='The Sierpiński Gasket', primary='strichartz', overview='Learn the gasket as a self-similar space with addresses, a finite boundary, graph approximations, and a canonical measure—not only as a picture.', units=[
   U('strichartz','§§1.1–1.2: graph approximations and self-similar measures.','gasket-graphs gasket-measure'),
   U('kigami-intro','§§1.1–1.4: shift space, addresses, self-similar structures, and their measures.','gasket-addresses'),
   U('strichartz','§4.1: the postcritically finite definition; first check it on the gasket rather than trying every later example.','gasket-pcf')], extras=['kigami-intro']),
 'city-harbor': dict(name='Reading Papers & Reproducing Results', primary='research-advice', overview='Learn a deliberate paper-reading and note-taking process. Then choose a small published example; a complete paper reproduction is optional practice, not a prerequisite for reading the next topic.', units=[
   U('research-advice','Choose the advice on learning, reading, and recording mathematical work. Make a vocabulary and hypothesis list while reading a short technical target.','harbor-reading'),
   U('levy','§1, equation (1.1) and Figure 1: use this finite construction to understand how to specify the source, assumptions, and scope of a reproduction.','fractal-reproduce-result'),
   U('research-advice','Read the guidance on research problems and the literature; distinguish a known exercise, an unclear question, and a possible extension.','fractal-question-plan'),
   U('writing','Read the advice on exposition and communicating assumptions. Learn what a reader needs to follow a proof or rerun a notebook.','harbor-reproducibility')], extras=['conformal']),
 'city-hilbert': dict(name='Hilbert Spaces & Operator Theory', primary='mira', overview='Work through the Hilbert-space foundations before unbounded operators and closed forms. The second resource supplies the form/operator bridge that a bounded-operator chapter alone does not cover.', units=[
   U('mira','§§7A–7B and 8A–8C: L² completeness, inner products, orthogonal projection, Riesz representation, and orthonormal expansions.','hilbert-l2 hilbert-completeness hilbert-projection hilbert-riesz'),
   U('mira','§§10C–10D: compact operators and their spectral theorem.','hilbert-spectral'),
   U('dirichlet','§§1.1–1.5: domains and self-adjoint operators, generators, quadratic forms, and their correspondence. Match the author’s generator sign to A=−Δ≥0 here.','hilbert-unbounded hilbert-forms')], extras=['linear-video']),
 'city-energy': dict(name='Energy & Resistance Forms', primary='strichartz', overview='Study how graph energies become a limiting form, how resistance controls functions, and which completeness and compactness facts make the construction work.', units=[
   U('strichartz','§§1.3–1.4: graph energies, harmonic extension, energy reduction and renormalization.','energy-renormalization energy-limit'),
   U('strichartz','§§1.5–1.6: electric networks and the effective resistance metric.','energy-resistance'),
   U('kigami-intro','§§2.3–2.4: resistance-form axioms, the resistance metric, and forms on limiting networks. Pair this with the compactness/function-space material already studied.','energy-form energy-compactness')], extras=['dirichlet','conformal']),
 'city-laplacian': dict(name='Laplacians & Boundary Problems', primary='strichartz', overview='Read the weak construction first, then pointwise formulas and boundary terms. Keep the sign, measure, domain, and boundary realization in your notes.', units=[
   U('strichartz','§§2.1–2.2: weak formulation and the pointwise graph-limit formula.','laplacian-weak laplacian-scaling'),
   U('strichartz','§§2.3–2.6: normal derivatives, Gauss–Green, gluing and Green’s function; distinguish Dirichlet from Neumann problems.','laplacian-boundary laplacian-green')], extras=['dirichlet','sg-calculus']),
 'city-spectral': dict(name='Spectral Theory on Fractals', primary='strichartz', overview='Connect the Hilbert-space theorem with the spectrum of a specified fractal Laplacian. Study one spectral-decimation family carefully before attempting generalizations.', units=[
   U('mira','§§10C–10D: revisit the compact self-adjoint spectral theorem; combine it with the closed-form and compact-embedding readings.','spectral-resolvent'),
   U('strichartz','§§3.1–3.4: Fourier expansions, spectral decimation, eigenvalues/multiplicities, and localized eigenfunctions.','spectral-computation spectral-decimation'),
   U('strichartz','§3.5: spectral asymptotics; distinguish an exponent, a two-sided estimate, and an oscillating prefactor.','spectral-counting')], extras=['scipy','kigami']),
 'city-heat': dict(name='Heat Equations & Semigroups', primary='dirichlet', overview='Use the semigroup/form/operator correspondence to understand heat evolution, conservation, dissipation, and kernels. Translate the source’s sign convention explicitly.', units=[
   U('dirichlet','§§1.1–1.5: spectral calculus, semigroups, generators, and quadratic forms.','heat-semigroup heat-dissipation'),
   U('dirichlet','§§2.1–2.3: Markovian semigroups, Dirichlet forms and Lp behavior; compare conservative and killed boundary realizations.','heat-boundaries'),
   U('barlow','Section 4: Dirichlet forms, Markov processes and kernels; use Section 2 for the gasket example.','heat-kernel')], extras=['strichartz']),
 'city-diffusion': dict(name='Diffusion & Heat Kernels', primary='barlow', overview='Add the probability needed to read a diffusion theorem: reversible walks, scaling, resistance estimates, and the hypotheses behind transition-density bounds.', units=[
   U('networks','Section 1: finite random walks and network correspondence. Then read Barlow Section 4 for the process/form connection, including continuous-time conventions.','diffusion-walks'),
   U('barlow','Sections 2–3: the gasket and fractional diffusions; separate volume, walk, and spectral scaling. “Fractional diffusion” here is not a course in fractional calculus.','diffusion-dimensions'),
   U('barlow','Sections 4 and 8: resistance/form estimates and transition-density estimates. Read one theorem with its exact metric, measure, boundary, and scale assumptions.','diffusion-estimates diffusion-theorem-map')], extras=['dirichlet']),
 'city-spaces': dict(name='Function Spaces & Energy Measures', primary='dirichlet', overview='Learn the intrinsic regularity language first. Treat detailed function-space papers as a second pass once the underlying form and generator are familiar.', units=[
   U('dirichlet','§§1.1–1.5 and Chapter 4: spectral powers, forms, smoothing, and the role of Sobolev-type inequalities.','spaces-energy spaces-sobolev'),
   U('dirichlet','§5.1: regular Dirichlet forms and energy measures. Use Strichartz §5.3 for the gasket-focused treatment.','spaces-energy-measures')], extras=['spaces','conformal','strichartz']),
 'city-beyond': dict(name='Other Self-Similar Sets & Sierpiński Carpets', primary='strichartz', overview='Learn what transfers beyond the standard gasket and what needs a new analytic construction. A common similarity pattern does not give every model the same energy or spectrum.', units=[
   U('strichartz','§§4.1–4.4: p.c.f. definitions, restriction/renormalization, examples and Laplacians.','beyond-pcf'),
   U('barlow','Read the introduction’s distinction between finitely and infinitely ramified models. Follow its cited carpet literature for depth; these notes do not provide a full carpet course.','beyond-carpets'),
   U('conformal','§1: identify what is fixed and what is changed when modifying the energy; compare the standard reference measure with alternative model choices.','beyond-models')], extras=['kigami']),
 'city-research': dict(name='Research Projects & Mathematical Writing', primary='writing', overview='Study how to frame, compare, and communicate an analysis project. Then choose a bounded paper or theorem in the direction you want to pursue; doing a project is a follow-up, not a hidden requirement to read the next resource.', units=[
   U('conformal','Choose a small target in §1 to learn how an analysis paper states its energy, Laplacian, assumptions, and computations; do not attempt the entire paper on the first pass.','research-analysis-replication'),
   U('research-advice','Select the advice on research problems, learning new material, and using the literature.','research-question research-investigation'),
   U('writing','Read the advice on exposition and revision. Learn to separate hypotheses, known results, your evidence, and unresolved gaps.','research-feedback')], extras=['spaces']),
 'city-branches': dict(name='Further Topics & Specializations', primary='strichartz', overview='Choose one direction that serves your interests. The starting points below are alternatives; studying every specialization is not part of core completion.', units=[
   U('strichartz','§§3.4–3.5 and §5.7: localized spectra, asymptotics, or solvability of equations. Choose one question.','branch-pde'),
   U('barlow','Sections 4, 7 and 8 for the diffusion route; use Baudoin §5.1 for energy measures.','branch-probability'),
   U('complex','Lecture notes 1–10: complex arithmetic, analytic functions, conformal maps, line integrals and Cauchy theory; then choose a dynamics-specific source.','branch-complex'),
   U('falconer','Choose the sections on mass distribution, projections, or self-affine sets that support your question. Use Rutar Chapter 2 as a free dimension-theory starting point.','branch-gmt'),
   U('linear','Inner products and invariant subspaces as a starting point for symmetry reductions; use a targeted algebra reference from the graduate shelf if needed.','branch-algebra'),
   U('lean','Chapters on logic, sets/functions, metric spaces, and measure theory. Select a small formalization rather than the entire theory.','branch-lean'),
   U('strichartz','§5.4 for fractal blow-ups and fractafolds; compare Chapter 4’s hypotheses before selecting another model.','branch-fractafolds')], extras=['dirichlet']),
}


def attach_guides(topics):
    # A single identity is shared by every use of a source. Existing goal IDs stay intact.
    for key, resource in RESOURCES.items():
        resource['id'] = key
    for key in ('cummings-proof', 'cummings-analysis'):
        if key not in GUIDES['city-trailhead']['extras']:
            GUIDES['city-trailhead']['extras'].append(key)
    for key in ('city-topology', 'city-measure'):
        if 'cummings-analysis' not in GUIDES[key]['extras']:
            GUIDES[key]['extras'].append('cummings-analysis')
    for topic in topics:
        guide=GUIDES[topic['id']]
        topic['name']=guide['name']
        topic['study']=dict(overview=guide['overview'], primary=RESOURCES[guide['primary']],
                            units=[dict(**u, source=RESOURCES[u['resource']]) for u in guide['units']],
                            extras=[RESOURCES[key] for key in guide['extras']])
        covered=[id for u in guide['units'] for id in u['outcomes']]
        assert set(covered)=={g['id'] for g in topic['goals']}, f'Missing study assignment: {topic["id"]}'
        assert len(covered)==len(set(covered)), f'Duplicate study assignment: {topic["id"]}'
        for goal in topic['goals']:
            unit=next(u for u in topic['study']['units'] if goal['id'] in u['outcomes'])
            goal['study']=dict(source=unit['source'], scope=unit['scope'])
