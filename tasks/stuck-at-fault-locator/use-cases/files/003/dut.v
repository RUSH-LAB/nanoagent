// dec2to4: structural netlist
module dec2to4 (en, a1, a0, y0, y1, y2, y3);
  input en, a1, a0;
  output y0, y1, y2, y3;
  wire na1, na0, t0, t1, t2, t3;
  not U1 (na1, a1);
  not U2 (na0, a0);
  and U3 (t0, na1, na0);
  and U4 (y0, t0, en);
  and U5 (t1, na1, a0);
  and U6 (y1, t1, en);
  and U7 (t2, a1, na0);
  and U8 (y2, t2, en);
  and U9 (t3, a1, a0);
  and U10 (y3, t3, en);
endmodule
