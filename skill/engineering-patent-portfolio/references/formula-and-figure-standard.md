# Formula and Figure Standard

## Formula Record

For every formula retain:

- stable equation ID;
- native MathML source;
- rendered Word OMML object;
- meaning of every symbol;
- units or dimensionless status;
- scientific or engineering basis;
- verification method;
- applicable boundary;
- evidence IDs or primary references.

Do not add equations for visual sophistication. Use an equation only when it defines a claimed relationship, implementation rule, physical balance, optimization objective, or validation criterion.

## Native Word Equations

Use MathML-to-OMML conversion so equations remain editable in Word. Do not leave raw strings such as `x_n*=arg max[...]`, underscores, or LaTeX source in the final DOCX. Do not rasterize equations unless the user explicitly requires a fixed-image artifact.

The provided renderer uses Microsoft's `MML2OMML.XSL`. On systems without Microsoft Office, provide MathML source and run the final OMML conversion on a compatible machine; never claim native conversion succeeded when it did not.

## Patent Figures

Use black lines on white background, consistent line weights and arrowheads, numbered components, short labels, orthogonal connectors, and no color-dependent meaning. Avoid crossed connectors, gradients, decorative shadows, and dense text. Preserve editable source (`.drawio`, `.svg`, or equivalent) plus a rendered preview.

Separate figure types:

1. architecture or apparatus structure;
2. method flow;
3. timing sequence;
4. state machine;
5. data merge or control relationship;
6. geometry or sectional view;
7. result plot, only when backed by reproducible data.

Generated illustrations may explain a mechanism, but label them as schematic. Field photos may support the technical disclosure; they do not replace formal patent line drawings or prove hidden behavior.

## Figure Validation

Check that every cited figure exists, every numeral is defined consistently, text remains legible in A4 print, arrows have unambiguous direction, captions do not claim unverified results, source and rendered files correspond, and no private information appears in photos or screenshots.
