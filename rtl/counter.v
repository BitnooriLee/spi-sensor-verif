module counter(input clk, input rst, input en, output reg [7:0] q);
always @(posedge clk) begin
    if (rst)
        q <= 0;
    else if(en)
        q <= q+1;
end
endmodule

