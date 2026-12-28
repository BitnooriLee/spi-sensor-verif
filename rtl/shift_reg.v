module shift_reg(input clk, input rst, input en, input din, output reg [7:0] q);
always @(posedge clk) begin
    if (rst)
        q <= 0;
    else if (en)
        q<= {q[6:0], din}; 
end
endmodule
