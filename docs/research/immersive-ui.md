# Immersive UI / motion design

## Decision
A simulated multidisciplinary design review selected an editorial fintech experience: dark emerald hero, layered metallic concept cards, CSS perspective and pointer tilt, finite entrance motion, scroll-triggered section reveals and a restrained, readable comparison workspace. No external designers or user study participated.

## Engineering
- React component owns a decorative scene; pointer movement updates bounded CSS custom properties, not React state. CSS 3D transforms are used rather than a WebGL mesh or external 3D runtime.
- Inline SVG chip and local CSS textures; no external fonts, images, analytics or network requests.
- Scroll reveal progressively enhances already visible content; no JavaScript-dependent hiding.
- Mobile keeps the concept art, uses stacked sections and does not require hover. Reduced-motion preferences disable animations, tilt and smooth scrolling.
- The Start comparison button focuses the spending heading and scrolls to it. Existing forms, API contracts, bank links, calculations and safeguards remain intact.
- Concept card art is not an issuer product or actual offer.

## Acceptance gates
Retain existing exact financial and browser fixtures. Check mobile scene visibility, keyboard focus, desktop pointer tilt/reset, reduced motion, layout overflow and zero external requests. Automated browser tests do not establish visual quality or accessibility conformance. Manual visual review and Render deployment remain release gates.

## Visual review
The first CI screenshots (run 48323790259) showed the concept caption overlapping the floating tag on both viewports, and the mobile capture occurred during the entrance animation. Reserved more scene height, raised the tag, softened the headline and fee wording, and added caption separation assertions and settled screenshots. Re-review the new artifacts before release.

The follow-up screenshots confirmed the caption spacing. The desktop tag still intersected a rotated card plane, so the tag was moved outside the 3D stage into a fixed foreground overlay. The decorative cards retain their pointer-responsive motion.
