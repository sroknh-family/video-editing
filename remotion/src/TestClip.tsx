import React from 'react';
import {loadFont} from '@remotion/fonts';
import {AbsoluteFill, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

loadFont({family: 'Khmer Battambang', url: staticFile('fonts/KhmerOSBattambang-Bold.ttf'), weight: '700'});

export const TestClip: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const enter = spring({frame, fps, config: {damping: 200}});
  const bar = interpolate(frame, [0, durationInFrames - 1], [0, 100]);
  return (
    <AbsoluteFill style={{background: '#17294a', color: '#fff', justifyContent: 'center', alignItems: 'center', fontFamily: 'Khmer Battambang', fontWeight: 700}}>
      <div style={{fontSize: 120, lineHeight: 1.8, opacity: enter, transform: `translateY(${(1 - enter) * 60}px)`}}>សួស្តី Remotion</div>
      <div style={{position: 'absolute', left: 0, bottom: 0, height: 24, width: `${bar}%`, background: '#f2a65e'}} />
    </AbsoluteFill>
  );
};
