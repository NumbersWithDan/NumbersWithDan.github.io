"""Exact checks for representative worked examples in the authored curriculum."""
from fractions import Fraction as F
import unittest


def gasket(level):
    side=2**level
    cells=[((0,0),(side,0),(0,side))]
    for _ in range(level):
        children=[]
        for a,b,c in cells:
            ab=tuple((a[i]+b[i])//2 for i in range(2))
            ac=tuple((a[i]+c[i])//2 for i in range(2))
            bc=tuple((b[i]+c[i])//2 for i in range(2))
            children.extend([(a,ab,ac),(ab,b,bc),(ac,bc,c)])
        cells=children
    edges={tuple(sorted((cell[i],cell[j]))) for cell in cells for i,j in [(0,1),(0,2),(1,2)]}
    vertices={v for edge in edges for v in edge}
    return cells,vertices,edges


class Examples(unittest.TestCase):
    def test_exact_gasket_graph_counts_and_degrees(self):
        for m in range(5):
            cells,vertices,edges=gasket(m)
            self.assertEqual(len(cells),3**m)
            self.assertEqual(len(vertices),(3**(m+1)+3)//2)
            self.assertEqual(len(edges),3**(m+1))
            boundary={(0,0),(2**m,0),(0,2**m)}
            for v in vertices:
                self.assertEqual(sum(v in edge for edge in edges),2 if v in boundary else 4)

    def test_harmonic_extension_and_energy_factor(self):
        _,_,edges=gasket(1)
        for a,b,c in [(F(1),F(0),F(0)),(F(-2),F(3),F(5)),(F(1,7),F(-4,3),F(2,5))]:
            u={(0,0):a,(2,0):b,(0,2):c,
               (1,0):(2*a+2*b+c)/5,(0,1):(2*a+b+2*c)/5,(1,1):(a+2*b+2*c)/5}
            for v in [(1,0),(0,1),(1,1)]:
                self.assertEqual(sum(u[v]-u[w if v==x else x] for x,w in edges if v in (x,w)),0)
            e1=sum((u[x]-u[y])**2 for x,y in edges)
            e0=(a-b)**2+(a-c)**2+(b-c)**2
            self.assertEqual(e1,F(3,5)*e0)
            self.assertEqual(F(5,3)*e1,e0)

    def test_conductance_path(self):
        midpoint=F(2,5)
        energy=2*(1-midpoint)**2+3*midpoint**2
        self.assertEqual(energy,F(6,5))
        self.assertEqual(1/energy,F(5,6))
        triangle_energy=1+F(1,2)**2+F(1,2)**2
        self.assertEqual(1/triangle_energy,F(2,3))

    def test_projection_error(self):
        # Integrate (x²-x+1/6)² exactly on [0,1].
        p=[F(1,6),F(-1),F(1)]
        square=[sum(p[i]*p[k-i] for i in range(3) if 0<=k-i<3) for k in range(5)]
        self.assertEqual(sum(coefficient/F(k+1) for k,coefficient in enumerate(square)),F(1,180))

    def test_reversible_mass_normalization(self):
        mass=[F(1,3),F(2,3)]
        rate=[1/m for m in mass]
        self.assertEqual(rate,[F(3),F(3,2)])
        self.assertEqual(mass[0]*rate[0],mass[1]*rate[1])


if __name__=='__main__':
    unittest.main()
