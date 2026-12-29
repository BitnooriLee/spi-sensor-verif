module clk_div #(parameter HALF = 4)(input clk, input rst, output reg clk_out);
reg [7:0] count;
always @(posedge clk) begin
    if (rst) begin
        clk_out <= 0;
        count <= 0;
    end
    else if(count == HALF -1) begin
        clk_out <= ~clk_out;
        count <= 0;
    end
    else
        count <= count + 1;      
end
endmodule

