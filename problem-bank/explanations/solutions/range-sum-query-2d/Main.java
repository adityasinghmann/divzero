import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static int[][] cornerSums(int[][] matrix) {
        //@ table
        int rows = matrix.length, cols = matrix[0].length;
        int[][] sum = new int[rows + 1][cols + 1];
        //@ walk
        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                //@ fill
                int both = sum[r][c + 1] + sum[r + 1][c] - sum[r][c];
                sum[r + 1][c + 1] = matrix[r][c] + both;
            //@ -
            }
        }
        //@ ready
        return sum;
    //@ -
    }

    static int ask(int[][] sum, int r1, int c1, int r2, int c2) {
        //@ ask
        int all = sum[r2 + 1][c2 + 1];
        int above = sum[r1][c2 + 1], left = sum[r2 + 1][c1], corner = sum[r1][c1];
        return all - above - left + corner;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int rows = next(), cols = next();
        int[][] matrix = new int[rows][cols];
        for (int[] row : matrix) {
            for (int c = 0; c < cols; c++) row[c] = next();
        }
        int[][] sum = cornerSums(matrix);
        StringBuilder out = new StringBuilder();
        for (int queries = next(); queries > 0; queries--) {
            out.append(ask(sum, next(), next(), next(), next())).append("\n");
        }
        System.out.print(out);
    //@ -
    }
}
