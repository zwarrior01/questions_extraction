much as order(s) of magnitude larger than the coefficient of volume expansion of typical liquids.

There is a simple relation between the coefficient of volume expansion (\(\alpha_V\)) and coefficient of linear expansion (\(\alpha_l\)). Imagine a cube of length, l, that expands equally in all directions, when its temperature increases by \(\Delta T\). We have

\[
\Delta l=\alpha_l l\Delta T
\]

so,

\[
\Delta V=(l+\Delta l)^3-l^3\simeq3l^2\Delta l \tag{10.7}
\]

In Equation (10.7), terms in \((\Delta l)^2\) and \((\Delta l)^3\) have been neglected since \(\Delta l\) is small compared to \(l\). So

\[
\Delta V=\frac{3V\Delta l}{l}=3V\alpha_l\Delta T \tag{10.8}
\]

which gives

\[
\alpha_V=3\alpha_l \tag{10.9}
\]

What happens by preventing the thermal expansion of a rod by fixing its ends rigidly? Clearly, the rod acquires a compressive strain due to the external forces provided by the rigid support at the ends. The corresponding stress set up in the rod is called **thermal stress**. For example, consider a steel rail of length 5 m and area of cross-section 40 cm² that is prevented from expanding while the temperature rises by 10 °C. The coefficient of linear expansion of steel is \(\alpha_l(\mathrm{steel})=1.2\times10^{-5}\ \mathrm{K}^{-1}\). Thus, the compressive strain is

\[
\frac{\Delta l}{l}=\alpha_l(\mathrm{steel})\Delta T=1.2\times10^{-5}\times10=1.2\times10^{-4}.
\]

Youngs modulus of steel is \(Y(\mathrm{steel})=2\times10^{11}\ \mathrm{N\ m}^{-2}\). Therefore, the thermal stress developed is

\[
\frac{\Delta F}{A}=Y_{\mathrm{steel}}\left(\frac{\Delta l}{l}\right)=2.4\times10^7\ \mathrm{N\ m}^{-2},
\]

which corresponds to an external force of

\[
\Delta F=AY_{\mathrm{steel}}\left(\frac{\Delta l}{l}\right)
=2.4\times10^7\times40\times10^{-4}\simeq10^5\ \mathrm{N}.
\]

If two such steel rails, fixed at their outer ends, are in contact at their inner ends, a force of this magnitude can easily bend the rails.

**Example 10.1** Show that the coefficient of area expansion, \((\Delta A/A)/\Delta T\), of a rectangular sheet of the solid is twice its linear expansivity, \(\alpha_l\).

**Answer**

\[
\Delta A_3=(\Delta a)(\Delta b), \qquad \Delta A_1=a(\Delta b), \qquad \Delta A_2=b(\Delta a)
\]

**Fig. 10.8**

Consider a rectangular sheet of the solid material of length a and breadth b (Fig. 10.8 ). When the temperature increases by \(\Delta T\), a increases by \(\Delta a=\alpha_l a\Delta T\) and b increases by \(\Delta b=\alpha_l b\Delta T\). From Fig. 10.8, the increase in area

\[
\Delta A=\Delta A_1+\Delta A_2+\Delta A_3
\]
\[
\Delta A=a\Delta b+b\Delta a+(\Delta a)(\Delta b)
\]
\[
=a\alpha_l b\Delta T+b\alpha_l a\Delta T+(\alpha_l)^2ab(\Delta T)^2
\]
\[
=\alpha_l ab\Delta T(2+\alpha_l\Delta T)=\alpha_l A\Delta T(2+\alpha_l\Delta T)
\]

Since \(\alpha_l\simeq10^{-5}\ \mathrm{K}^{-1}\), from Table 10.1, the product \(\alpha_l\Delta T\) for fractional temperature is small in comparision with 2 and may be neglected. Hence,

\[
\frac{\Delta A}{A}=2\alpha_l\Delta T.
\]

**Example 10.2** A blacksmith fixes iron ring on the rim of the wooden wheel of a horse cart. The diameter of the rim and the iron ring are 5.243 m and 5.231 m, respectively at 27 °C. To what temperature should the ring be heated so as to fit the rim of the wheel?

**Answer**

Given, \(T_1=27\ ^\circ\mathrm{C}\)

\[
L_{T_1}=5.231\ \mathrm{m},\qquad L_{T_2}=5.243\ \mathrm{m}
\]

So,

\[
L_{T_2}=L_{T_1}\left[1+\alpha_l(T_2-T_1)\right]
\]

\[
5.243\ \mathrm{m}=5.231\ \mathrm{m}\left[1+1.20\times10^{-5}\ \mathrm{K}^{-1}(T_2-27\ ^\circ\mathrm{C})\right]
\]

or \(T_2=218\ ^\circ\mathrm{C}\).
