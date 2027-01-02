// Ángulo de la foto de cada modelo. En los escenarios: cam = [posición, punto al que mira] en metros
const C = [7, 4.5, 9, 0, .8, 0];
export default {
  azotea_noche: {cam: C}, azotea_ocaso: {cam: C}, cuarto_noche: {cam: C}, cuartos: {cam: C}, estacion_de_tren: {cam: C}, terminal_de_autobus: {cam: C}, portal_lluvia: {cam: C}, piso_ciudad: {cam: C}, muelle: {cam: C}, noria: {cam: [14, 7, 20, 0, 4, 0]}, girasoles: {cam: C},
  calle: {cam: [0, 2.2, 16, 0, 2.6, -6]}, colina_primavera: {cam: C}, colina_otono: {cam: C}, colina_invierno: {cam: C}, colina_ocaso: {cam: C}, casa_del_abuelo: {cam: [5.5, 3.2, 8.5, 0, 1.4, 0]}, casa_de_la_pareja: {cam: [3.5, 2.6, 6, 0, 1.2, -2]}, esclusas_de_panama: {cam: [420, 260, 620, 0, 10, 0]},
  perro_kangal: {anim: 'andar', giro: 55}, lobo_negro: {anim: 'galope', giro: 40}, lobo_gris: {anim: 'andar', giro: 55}, nino: {giro: 65, alza: 8}, papa: {giro: 65, alza: 8, anim: 'andar'}, el: {giro: 20, alza: 6}, ella: {giro: 20, alza: 6}, capibara: {giro: 50, alza: 12}, caiman: {giro: 50, alza: 25, zoom: .95}, fragata: {giro: 30, alza: 25},
  telefono: {zoom: .85}, telefono_apagado: {zoom: .85}, lapiz: {zoom: .9, giro: 20}, lingote: {zoom: .8}, libreta_abierta: {zoom: .8, alza: 45}, album_de_fotos: {zoom: .8, alza: 45}, maleta: {zoom: .85}, burj_khalifa: {alza: 8, zoom: .95}, arbol_tropical: {alza: 30},
};
