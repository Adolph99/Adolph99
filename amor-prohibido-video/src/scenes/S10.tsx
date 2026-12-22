import React from 'react';
import {Backdrop} from '../components/Backdrop';
import {Figure, FigProps, chestOf} from '../components/Figure';
import {ThreadPath} from '../components/Thread';
import {C, H, W, lerp, ramp, rnd, useT} from '../theme';
import {Sparkle} from './_ag2Common';

const MX = 628, MY = 705, RX = 318, RY = 424;

export const S10: React.FC = () => {
  const t = useT();
  const gold = ramp(t, 59.45, 61.0);
  const gone = ramp(t, 61.45, 62.6);
  const ph = Math.max(0, t - 63.1);
  const pulse = t > 63.0 ? Math.sin(ph * Math.PI * 1.55) ** 2 * ramp(t, 63.0, 63.3) : 0;
  const grow = ramp(t, 63.1, 64.6);
  const cam = 1 + 0.05 * ramp(t, 56.7, 65.3, (x) => x);
  const wipe = lerp(1160, 380, ramp(t, 59.45, 60.7));
  const breath = Math.sin(t * 1.9) * 3;
  const real: FigProps = {x: 190, y: 1215, scale: 1.14, kind: 'b', arm: 0.12};
  const refl: FigProps = {x: 668, y: 1130, scale: 1.16 * (1 + 0.018 * pulse + 0.05 * grow), kind: 'b', flip: true, arm: 0.12};
  const a = chestOf(real), b = chestOf(refl);
  const enter = ramp(t, 61.45, 62.4);
  const e: [number, number] = [lerp(MX - RX + 8, b[0], enter), lerp(800, b[1], enter)];
  const s: [number, number] = [lerp(a[0], -30, gone), lerp(a[1], 1090, gone)];
  return (
    <>
      <Backdrop mood="void" ground={false} glowX={MX} glowY={MY} glow={0.7 + 0.3 * gold} />
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        <defs>
          <linearGradient id="S10glass" x1="0" y1="0" x2="0.3" y2="1"><stop offset="0" stopColor="#3b3562" /><stop offset="0.6" stopColor="#231f40" /><stop offset="1" stopColor="#141128" /></linearGradient>
          <linearGradient id="S10frame" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#ffe3ae" /><stop offset="0.3" stopColor="#b98250" /><stop offset="0.6" stopColor="#6d4432" /><stop offset="0.82" stopColor="#d7a262" /><stop offset="1" stopColor="#5a382e" /></linearGradient>
          <linearGradient id="S10body" gradientUnits="userSpaceOnUse" x1="0" y1="-600" x2="0" y2="0"><stop offset="0" stopColor="#fff8dc" /><stop offset="0.45" stopColor="#ffdc8c" /><stop offset="1" stopColor="#f7a95a" /></linearGradient>
          <radialGradient id="S10halo"><stop offset="0" stopColor="#ffe6b0" stopOpacity="0.95" /><stop offset="0.45" stopColor={C.ember} stopOpacity="0.45" /><stop offset="1" stopColor={C.ember} stopOpacity="0" /></radialGradient>
          <clipPath id="S10clip"><ellipse cx={MX} cy={MY} rx={RX} ry={RY} /></clipPath>
        </defs>
        <g transform={`translate(${MX} ${MY}) scale(${cam}) translate(${-MX} ${-MY})`}>
          <ellipse cx={MX} cy={MY} rx={RX + 150} ry={RY + 150} fill="url(#S10halo)" opacity={0.14 + 0.2 * gold + 0.22 * grow + 0.12 * pulse} />
          <ellipse cx={MX} cy={MY} rx={RX} ry={RY} fill="url(#S10glass)" />
          <g clipPath="url(#S10clip)">
            {/* halo y rayos del reflejo idealizado */}
            <g opacity={gold}>
              <ellipse cx={b[0]} cy={b[1] - 90} rx={360 + 70 * grow + 30 * pulse} ry={430 + 70 * grow + 30 * pulse} fill="url(#S10halo)" />
              {Array.from({length: 14}, (_, i) => {
                const an = (i / 14) * Math.PI * 2 + t * 0.12;
                return <path key={i} d={`M${b[0]} ${b[1] - 140} L${b[0] + Math.cos(an - 0.05) * 520} ${b[1] - 140 + Math.sin(an - 0.05) * 520} L${b[0] + Math.cos(an + 0.05) * 520} ${b[1] - 140 + Math.sin(an + 0.05) * 520} Z`} fill="#ffe6b0" opacity={0.1 + 0.08 * grow + 0.06 * pulse} />;
              })}
              <circle cx={b[0]} cy={refl.y - 535 * 1.18} r={86 + 5 * pulse} fill="none" stroke="#fff0c4" strokeWidth={5} opacity={0.75} />
            </g>
            <g transform={`translate(0 ${breath})`}>
              <Figure {...refl} fill="#0f0c1a" rim="#8f86b4" />
              <clipPath id="S10wipe"><rect x={0} y={wipe} width={W} height={H} /></clipPath>
              <g clipPath="url(#S10wipe)"><Figure {...refl} fill="url(#S10body)" rim="#fffbe8" /></g>
              {gold > 0 && gold < 1 && (
                <g opacity={Math.min(1, 4 * Math.sin(gold * Math.PI))}>
                  <ellipse cx={b[0]} cy={wipe} rx={200} ry={30} fill="url(#S10halo)" />
                  {[-110, -45, 30, 100].map((dx, i) => <Sparkle key={dx} x={b[0] + dx} y={wipe + Math.sin(t * 9 + i) * 10} r={18 + (i % 2) * 10} fill="#fff8dc" />)}
                </g>
              )}
            </g>
            {Array.from({length: 22}, (_, i) => {
              const k = (t * (0.12 + rnd(i) * 0.14) + rnd(i, 1)) % 1;
              return <Sparkle key={i} x={MX + (rnd(i, 2) - 0.5) * RX * 1.8} y={MY + RY * 0.8 - k * RY * 1.6} r={(7 + rnd(i, 3) * 16) * (1 + 0.3 * pulse)} fill="#fff1d0" opacity={gold * Math.sin(k * Math.PI)} />;
            })}
            <path d={`M${MX - 270} ${MY - 40} L${MX - 80} ${MY - 380} M${MX - 260} ${MY + 60} L${MX - 170} ${MY - 100}`} stroke="#fff" strokeWidth={22} opacity={0.07} strokeLinecap="round" />
          </g>
          {/* marco ornamentado */}
          <ellipse cx={MX} cy={MY} rx={RX + 17} ry={RY + 17} fill="none" stroke="url(#S10frame)" strokeWidth={36} />
          <ellipse cx={MX} cy={MY} rx={RX - 1} ry={RY - 1} fill="none" stroke="#ffe3ae" strokeWidth={4} opacity={0.85} />
          <ellipse cx={MX} cy={MY} rx={RX + 35} ry={RY + 35} fill="none" stroke="#d7a262" strokeWidth={5} />
          {Array.from({length: 48}, (_, i) => {
            const an = (i / 48) * Math.PI * 2;
            return <circle key={i} cx={MX + Math.cos(an) * (RX + 17)} cy={MY + Math.sin(an) * (RY + 17)} r={8} fill="#8a5a3a" stroke="#ffe3ae" strokeWidth={2.5} />;
          })}
          {/* coronas de volutas arriba y abajo */}
          {[[MY - RY - 34, 1], [MY + RY + 34, -1]].map(([y, d]) => (
            <g key={d} transform={`translate(${MX} ${y}) scale(1 ${d})`}>
              <path d="M0 -44 C22 -30 26 -8 0 8 C-26 -8 -22 -30 0 -44 Z" fill="url(#S10frame)" />
              {[1, -1].map((m) => <path key={m} transform={`scale(${m} 1)`} d="M8 2 C40 -34 92 -34 100 -4 C104 16 76 22 70 6 C68 -4 80 -10 86 -2 M14 8 C60 -6 90 26 150 30" fill="none" stroke="url(#S10frame)" strokeWidth={12} strokeLinecap="round" />)}
              <circle cy={-14} r={9} fill="#fff0c4" />
            </g>
          ))}
          {/* persona real */}
          <g opacity={1 - gone} transform={`translate(0 ${breath})`}>
            <ellipse cx={real.x} cy={1215} rx={140} ry={18} fill="#000" opacity={0.5} />
            <Figure {...real} fill="#08060f" rim="#9d93a8" />
          </g>
          <ThreadPath d={`M${s[0]} ${s[1] + breath} C${lerp(s[0], e[0], 0.3)} ${Math.max(s[1], e[1]) + 190} ${lerp(s[0], e[0], 0.75)} ${Math.max(s[1], e[1]) + 90 + Math.sin(t * 1.4) * 15} ${e[0]} ${e[1] + breath}`} width={6} />
          <circle cx={e[0]} cy={e[1] + breath} r={16 + 10 * pulse} fill={C.thread} opacity={0.5} />
          <circle cx={e[0]} cy={e[1] + breath} r={7} fill="#ffd0c0" />
        </g>
      </svg>
    </>
  );
};
