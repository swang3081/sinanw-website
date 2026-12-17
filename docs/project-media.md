# Project media provenance

The HamWave, OGPP, VPFM, and EVM pages use figures from their authors' arXiv
source archives. Sources were checked on December 14, 2026. Author affiliations,
captions, and numerical claims were checked against the corresponding paper
version; existing abstracts and BibTeX entries were retained.

Each selected PDF is copied byte-for-byte into `public/<project>/figures/`.
The page links each PNG preview to that original PDF, preserving the source
resolution and vector labels. PNG previews are lossless document renders,
not newly compressed JPEGs. Original-PDF SHA-256 hashes were checked against
the extracted source files, and previews were visually inspected.

The filenames below identify both `<stem>.png` and `<stem>.pdf` in each project's
figures directory. Dimensions describe the browser PNG, not a limit on the
linked original PDF. Paper copyrights and licenses remain with their owners.

## LoCoSplat

The ICLR 2027 revision supplies the abstract and the RealEstate10K, efficiency,
ACID and ScanNet tables. Cross-checked on December 17, 2026 against the authors'
revised manuscript and the [accepted-version results in the code repository](https://github.com/swang3081/LoCoSplat/blob/439bdeb8c6cfe325ad7b9231a1b7fa11c1f771ec/README.md#results).
The manuscript includes additional baselines in the efficiency and transfer tables.
The [arXiv v1 source](https://arxiv.org/src/2610.04351v1) supplies the five
figures below. All five still match the revised manuscript byte for byte.
The checkpoints are available on [Hugging Face](https://huggingface.co/swang3081/LoCoSplat)
and [GitHub Releases](https://github.com/swang3081/LoCoSplat/releases/tag/v1.0.0).

The sliders use selected 24-view examples with retrained VolSplat at its default
D=128 and LoCoSplat at D=64. The separate matched D=64 VolSplat quality result
is reported only at 24 views. Check the latest manuscript and public code
repository together when updating the scores, since arXiv v1 predates the revision.

| Output stem | Original PDF in `figures/` | PNG dimensions | Content |
| --- | --- | --- | --- |
| `realestate-24` | `vis_re10k_more_24v_nolabels.pdf` | 6 × 256 × 256 | VolSplat and LoCoSplat panels from columns 4 and 5 of rows 1, 3 and 5 |
| `pipeline` | `LoCoSplat_second_figure_refined-resize.pdf` | 2696 × 624 | Full pipeline |
| `local-context` | `LoCoSplat_second_figure_refined_new.pdf` | 2220 × 560 | Local average and pointwise fusion |
| `acid` | `vis_acid_nolabels_redrec.pdf` | 1828 × 780 | Zero-shot transfer |
| `scannet` | `vis_scannet_nolabels_redrec.pdf` | 1828 × 1042 | Fine-tuned indoor results |

Each linked PDF matches the archive byte for byte. The six slider images
(`{terrace,kitchen,living-room}-{volsplat,locosplat}.png`) match their original
pixels. The homepage and sharing preview `teaser.png` shows the first three
rows of the same PDF at 1566 × 780. The two diagrams omit blank margins in
their previews. Render ACID and ScanNet as PDF pages to respect the vertical
transform on each embedded image. Column labels follow the paper's TeX.

## HamWave

- [Paper, arXiv 2608.25203v1](https://arxiv.org/abs/2608.25203v1)
- [Source archive](https://arxiv.org/src/2608.25203v1)
- [Readable paper](https://arxiv.org/html/2608.25203v1)
- License: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- Main video: [YouTube](https://www.youtube.com/watch?v=4OmikmRc6VI)

| Output stem | PDF in the archive's `figures/` directory | PNG dimensions | Content |
| --- | --- | --- | --- |
| `overview` | `teaser_nearbig_changeorder_recolored.pdf` | 3200 × 1132 | Near and far views of coupled waves and flows |
| `seaplane` | `seaplane_horizontal.pdf` | 3200 × 677 | Seaplane landing |
| `chasing-boats` | `twoboat.pdf` | 3200 × 896 | Interacting boat wakes |
| `coupling` | `ocean_illustration.pdf` | 2727 × 1371 | Two-way coupling diagram |
| `stokes-accuracy` | `combined_4line.pdf` | 2600 × 1560 | Nonlinear Stokes-wave validation |
| `dispersion-comparison` | `dispersion_compare_fix0.8.pdf` | 3200 × 966 | Wave propagation through the interface |
| `wake-comparison` | `single_boat_compare_wave_with3dbox.pdf` | 2600 × 4782 | Seven-way wake comparison |

The coupling diagram was rendered at 4200px wide, then only its empty exterior
margin was removed. Diagram content and labels are intact; its original PDF is
unchanged. Other previews retain the full PDF page. The tall wake comparison
uses the narrow figure layout.

Performance statements identify their experiments: the standalone wave-model
comparison, the tested SWE/BEM/Airy baselines, and the single-boat coupled scene.
The page also retains the method's scope: a single-valued surface cannot overturn,
and demanding scenes can still exhibit instability or interface reflections.

## OGPP

- [Paper, arXiv 2605.02222v1](https://arxiv.org/abs/2605.02222v1)
- [Source archive](https://arxiv.org/src/2605.02222v1)
- [Readable paper](https://arxiv.org/html/2605.02222v1)
- License: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- Main video: [YouTube](https://www.youtube.com/watch?v=0qnH2FTr0RY)

| Output stem | Source PDF | PNG dimensions | Content |
| --- | --- | --- | --- |
| `overview` | `teaser_1_4_miniin.pdf` | 3200 × 901 | Particle generation overview |
| `method` | `workflow_justlarge.pdf` | 2800 × 1575 | Framework diagram |
| `minimal-surfaces` | `minimal_surface_comparison_with_x0.pdf` | 3200 × 1077 | Minimal-surface analogue |
| `shapenet-comparison` | `airplane_compare_40_200.pdf` | 3200 × 827 | ShapeNet airplane comparison |
| `normal-generation` | `airplane_pcd_normal_4fr.pdf` | 3200 × 448 | Normal generation from terminal velocity |
| `coral-comparison` | `coral_comparison_5.pdf` | 3200 × 1144 | Coral Cuff reconstruction |
| `single-shape` | `all_thini10k.pdf` | 2400 × 3414 | Additional single-shape reconstructions |

All previews retain the full source PDF page without recoloring or cropping.
The one-step minimal-surface claim concerns a 2D analogue, not arbitrary 3D
surface generation. The ShapeNet step/parameter comparisons specify the named
baselines and settings; they are not presented as universal runtime speedups.

## VPFM

- [Paper, arXiv 2505.21946v1](https://arxiv.org/abs/2505.21946v1)
- [Source archive](https://arxiv.org/src/2505.21946v1)
- [Readable paper](https://arxiv.org/html/2505.21946v1)
- License: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- Main video: [YouTube](https://www.youtube.com/watch?v=8DukQvmr2EI)
- Existing coverage: [Technical Papers Trailer](https://www.youtube.com/watch?v=HfHC0wNYry8)
  and [2-Minute Papers](https://www.youtube.com/watch?v=rRMlhHDCNr0)

| Output stem | Source PDF | PNG dimensions | Content |
| --- | --- | --- | --- |
| `teaser` | `teaser/teaser_3diff_novort_small_pdf.pdf` | 2600 × 800 | Plesiosaur, David, and propeller |
| `plesiosaur` | `3D_experiments/plesiosaur_224_small_pdf.pdf` | 2600 × 910 | Moving flippers and their wakes |
| `propeller` | `3D_experiments/propeller_26_small_pdf.pdf` | 2600 × 914 | Two rotation directions |
| `particle-flow-map` | `illustration/adaptiveFlowMap_grid_1.pdf` | 2600 × 1463 | Particle trajectories and grid transfers |
| `leapfrog-comparison` | `3D_experiments/3D_leapfrogs_compare_7_large_small_final.pdf` | 2600 × 1764 | Shorter-domain benchmark comparison |
| `evolved-hessian` | `3D_experiments/trefoil_side_24_dTdx_small.pdf` | 2600 × 734 | Interpolated versus evolved Hessian |
| `cut-cell-boundary` | `3D_experiments/ballring_24_cutcell_small_pdf.pdf` | 2600 × 733 | Ring passing a static ball |

All previews retain the full source PDF page. The seven-leap result is identified
as an extended-domain experiment; the comparison image displays the shorter
domain. The page distinguishes cut-cell no-through conditions from approximate
no-slip treatment via simplified Brinkmann penalization.

## EVM

- [Paper, arXiv 2409.06201v2](https://arxiv.org/abs/2409.06201v2)
- [Source archive](https://arxiv.org/src/2409.06201v2)
- [Readable paper](https://arxiv.org/html/2409.06201v2)
- The arXiv record uses its perpetual non-exclusive distribution license;
  this page reuses the author's own project material and does not assign a new license.
- Main video: [YouTube](https://www.youtube.com/watch?v=okVnD-rCYrw)

| Output stem | Source PDF | PNG dimensions | Content |
| --- | --- | --- | --- |
| `delta-wing` | `sinan_delta_large_final.pdf` | 2600 × 730 | Delta-wing turbulent flow |
| `gliding-eagle` | `eagle_1_4_final.pdf` | 2600 × 364 | Wake behind wings and tail |
| `vortex-collision` | `headon_14_final.pdf` | 2600 × 364 | Head-on vortex collision |
| `discretization` | `discrete_3_final.pdf` | 2600 × 1088 | Staggered grid and curl operators |
| `leapfrog-comparison` | `3D_leapfrog_smoke_6x5_final_result.pdf` | 2600 × 1764 | 3D leapfrog methods |
| `vorticity-divergence` | `divw_comp_2.pdf` | 2600 × 733 | Bi-directional marching ablation |
| `moving-paddle` | `sinan_moving_pad_final_114.pdf` | 2600 × 364 | Vortex shedding from a moving paddle |

The discretization preview renders only the figure region of a PDF with large
empty margins. All diagram marks remain, and the original PDF is unchanged.
Other previews retain their complete PDF pages.

The page credits NFM and the streamfunction variant for also preserving four
leaps. The approximately 80× number refers to maximum numerical vorticity
divergence in a specific ablation. The 10–20× number refers to coupled versus
separate Poisson solves for oblique-collision and trefoil tests, with the similar
leapfrog solve costs explicitly noted.

## Reproduction and maintenance

Standard previews use Poppler with the selected width and original aspect ratio:

```sh
pdftoppm -png -singlefile -scale-to-x WIDTH -scale-to-y -1 SOURCE.pdf OUTPUT_PREFIX
```

Preserve the original PDF when changing a preview or its presentation. Use
`original`, descriptive `alt`, and a paper-grounded `caption` in the corresponding
`src/data/<project>.json` figure entry. Run the standard build and resource checks,
then inspect the affected page on desktop and mobile.

Videos use the existing YouTube embeds. They were not downloaded, edited, or
re-encoded. The original Carrd media and `migration/original/` remain separate
from these newly extracted paper figures.
