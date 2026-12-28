import java.io.*;
import java.util.*;

public class Main {
    static int cheapestPath(int[][] grid) {
        //@ table
        final int WALL = 1000000000;
        int rows = grid.length, cols = grid[0].length;
        int[][] cost = new int[rows][cols];
        //@ cells
        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                //@ first
                if (r == 0 && c == 0) {
                    cost[r][c] = grid[r][c];
                //@ cheaper
                } else {
                    int above = r > 0 ? cost[r - 1][c] : WALL;
                    int left = c > 0 ? cost[r][c - 1] : WALL;
                    cost[r][c] = grid[r][c] + Math.min(above, left);
                }
            //@ -
            }
        }
        //@ done
        return cost[rows - 1][cols - 1];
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
        System.out.println(cheapestPath(grid));
    //@ -
    }
}
