"""Pangea Próxima (hipótesis de C. Scotese), colocada a mano: el Atlántico se vuelve a cerrar y todo se junta alrededor de lo que queda del Índico."""
import placas as P
C = dict(AFR=(18, 5), ARA=(46, 23), MAD=(47, -19), IND=(79, 22), AUS=(134, -25), ZEA=(170, -40), ANT=(80, -80), NAM=(-98, 45), GRN=(-42, 72), EUR=(60, 55), IB=(-4, 40), SAM=(-60, -15), NCH=(118, 39), SCH=(111, 27), TIB=(88, 33), SEA=(108, 8), IRN=(55, 34))
# edad: {placa: (centro, giro)}; las que faltan se mueven pegadas a la placa de PEGA
E = {
 60: dict(AFR=((17, 9), 3), EUR=((61, 55), -3), IND=((80, 24), 0), AUS=((131, -13), 3), ZEA=((165, -28), 3), ANT=((80, -78), 0), NAM=((-103, 46), -3), GRN=((-46, 73), -3), SAM=((-66, -13), 0), SEA=((108, 9), 0)),
 140: dict(AFR=((17, 12), 5), EUR=((63, 55), -7), IND=((80, 25), 0), AUS=((126, -6), 8), ZEA=((160, -18), 8), ANT=((85, -66), 0), NAM=((-92, 45), 2), GRN=((-44, 72), 0), SAM=((-58, -14), 4), SEA=((109, 10), 0)),
 250: dict(AFR=((16, 13), 6), EUR=((66, 55), -12), IND=((79, 25), 0), AUS=((112, -14), 24), SEA=((109, 12), 0))}
PEGA = dict(ARA="EUR", MAD="AFR", IB="EUR", NCH="EUR", SCH="EUR", TIB="EUR", IRN="EUR")
def _q(p, t): return P.pose(C[p], *E[t][p]) if p in E[t] else _q(PEGA[p], t)
A, U = _q("AFR", 250), _q("AUS", 250); f = lambda p: P.tabla(p, 200)
def _g(lon, lat, a): return P.eje(P.v3(lon, lat), a)      # retoque: giro sobre un polo
FIN = dict(NAM=P.mul(_g(-10, 60, -4), P.mul(A, f("NAM"))), GRN=P.mul(_g(-10, 60, -11), P.mul(A, f("GRN"))), SAM=P.mul(_g(60, 40, 4), P.mul(A, f("SAM"))),      # las Américas vuelven a encajar en África
           ANT=P.mul(U, P.mul(P.inv(f("AUS")), f("ANT"))), ZEA=P.mul(U, P.claves(P.KR["ZEA"], -200)))                      # la Antártida, otra vez pegada a Australia
def _q2(p, t): return FIN[p] if t == 250 and p in FIN else _q(p, t)
FUT = {p: [(0, P.ID)] + [(t, _q2(p, t)) for t in E] for p in C}
