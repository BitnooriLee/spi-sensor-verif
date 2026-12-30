module spi_ctrl #(parameter HALF = 2) (
    input clk, input rst,
    input start,            
    output reg busy,  
    output reg done,         
    output reg [15:0] data,  
    output reg cs_n,         
    output reg sclk,
    input miso);

reg [7:0]  count;
reg [4:0]  bit_cnt;
reg [15:0] shreg;

always @(posedge clk) begin
    done <= 0;                         
    if (rst) begin
        busy <= 0;
        done <= 0;
        data <= 0;
        cs_n <= 1;
        sclk <= 0;
    end
    else if (!busy) begin             
        if (start) begin
            cs_n <= 0;
            busy <= 1;
            count <=0;
            bit_cnt <= 0;
        end
    end
    else begin                         
        if (count == HALF - 1) begin
            count <= 0;
            if (sclk == 0) begin      
                sclk <= 1;
                shreg <= {shreg[14:0], miso};
                bit_cnt <= bit_cnt+1; 
            end
            else begin                 
                sclk <= 0;
                if (bit_cnt == 16) begin
                    cs_n <= 1;
                    busy <= 0;
                    data <= shreg;
                    done <= 1;
                end
            end
        end
        else
            count <= count + 1;
    end
end
endmodule
