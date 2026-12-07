// cmp2: structural netlist
module cmp2 (a1, a0, b1, b0, gt, eq);
  input a1, a0, b1, b0;
  output gt, eq;
  wire x1, x0, nb1, g1, nb0, g0, e1, g0e;
  xor U1 (x1, a1, b1);
  xor U2 (x0, a0, b0);
  nor U3 (eq, x1, x0);
  not U4 (nb1, b1);
  and U5 (g1, a1, nb1);
  not U6 (nb0, b0);
  and U7 (g0, a0, nb0);
  not U8 (e1, x1);
  and U9 (g0e, g0, e1);
  or U10 (gt, g1, g0e);
endmodule
