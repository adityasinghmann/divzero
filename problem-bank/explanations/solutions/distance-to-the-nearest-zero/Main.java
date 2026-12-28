import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static final int[][] STEPS = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    static int[][] nearestZero(int[][] matrix) {
        //@ start
        int rows = matrix.length, cols = matrix[0].length, steps = 0;
        int[][] distance = new int[rows][cols];
        List<int[]> ring = new ArrayList<>();
        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                distance[r][c] = matrix[r][c] == 0 ? 0 : -1;
                if (matrix[r][c] == 0) ring.add(new int[] {r, c});
            }
        }
        //@ ring
        while (!ring.isEmpty()) {
            steps++;
            List<int[]> next = new ArrayList<>();
            //@ spread
            for (int[] cell : ring) {
                for (int[] step : STEPS) {
                    int y = cell[0] + step[0], x = cell[1] + step[1];
                    if (y < 0 || x < 0 || y == rows || x == cols) continue;
                    if (distance[y][x] != -1) continue;
                    distance[y][x] = steps;
                    next.add(new int[] {y, x});
                }
            }
            //@ next
            ring = next;
        //@ -
        }
        //@ done
        return distance;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int rows = next(), cols = next();
        int[][] matrix = new int[rows][cols];
        for (int[] row : matrix) {
            for (int c = 0; c < cols; c++) row[c] = next();
        }
        StringBuilder out = new StringBuilder();
        for (int[] row : nearestZero(matrix)) {
            for (int c = 0; c < cols; c++) out.append(c > 0 ? " " : "").append(row[c]);
            out.append("\n");
        }
        System.out.print(out);
    //@ -
    }
}
