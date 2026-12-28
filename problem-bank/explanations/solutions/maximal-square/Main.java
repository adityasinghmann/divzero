import java.io.*;
import java.util.*;

public class Main {
    static int largestSquare(String[] matrix) {
        //@ table
        int rows = matrix.length, cols = matrix[0].length();
        int[][] side = new int[rows + 1][cols + 1];
        int best = 0;
        //@ cells
        for (int r = 1; r <= rows; r++) {
            for (int c = 1; c <= cols; c++) {
                //@ zero
                if (matrix[r - 1].charAt(c - 1) == '0') {
                    side[r][c] = 0;
                //@ grow
                } else {
                    int above = side[r - 1][c], left = side[r][c - 1];
                    int corner = side[r - 1][c - 1];
                    side[r][c] = 1 + Math.min(corner, Math.min(above, left));
                    best = Math.max(best, side[r][c]);
                }
            //@ -
            }
        }
        //@ done
        return best * best;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int rows = Integer.parseInt(new StringTokenizer(in.readLine()).nextToken());
        String[] matrix = new String[rows];
        for (int r = 0; r < rows; r++) matrix[r] = in.readLine().trim();
        System.out.println(largestSquare(matrix));
    //@ -
    }
}
