import java.io.*;
import java.util.*;

public class Main {
    static long countPaths(int[][] grid) {
        //@ table
        int rows = grid.length, cols = grid[0].length;
        long[][] ways = new long[rows][cols];
        //@ cells
        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                //@ blocked
                if (grid[r][c] == 1) {
                    ways[r][c] = 0;
                //@ first
                } else if (r == 0 && c == 0) {
                    ways[r][c] = 1;
                //@ add
                } else {
                    long above = r > 0 ? ways[r - 1][c] : 0;
                    long left = c > 0 ? ways[r][c - 1] : 0;
                    ways[r][c] = above + left;
                }
            //@ -
            }
        }
        //@ done
        return ways[rows - 1][cols - 1];
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int rows = Integer.parseInt(tokens.nextToken());
        int cols = Integer.parseInt(tokens.nextToken());
        int[][] grid = new int[rows][cols];
        for (int[] row : grid) {
            tokens = new StringTokenizer(in.readLine());
            for (int c = 0; c < cols; c++) {
                row[c] = Integer.parseInt(tokens.nextToken());
            }
        }
        System.out.println(countPaths(grid));
    //@ -
    }
}
