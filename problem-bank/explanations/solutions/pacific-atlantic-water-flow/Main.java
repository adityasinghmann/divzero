import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static final int[][] STEPS = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    static List<int[]> bothOceans(int[][] h) {
        //@ start
        int rows = h.length, cols = h[0].length;
        boolean[][][] wet = new boolean[2][rows][cols];
        //@ ocean
        for (int ocean = 0; ocean < 2; ocean++) {
            Queue<int[]> waiting = new ArrayDeque<>();
            for (int r = 0; r < rows; r++) {
                for (int c = 0; c < cols; c++) {
                    boolean coast = ocean == 0 ? r * c == 0
                        : r == rows - 1 || c == cols - 1;
                    if (coast) {
                        wet[ocean][r][c] = true;
                        waiting.add(new int[] {r, c});
                    }
                }
            }
            //@ take
            while (!waiting.isEmpty()) {
                int[] cell = waiting.remove();
                int r = cell[0], c = cell[1];
                //@ climb
                for (int[] step : STEPS) {
                    int y = r + step[0], x = c + step[1];
                    if (y < 0 || x < 0 || y == rows || x == cols) continue;
                    if (wet[ocean][y][x] || h[y][x] < h[r][c]) continue;
                    wet[ocean][y][x] = true;
                    waiting.add(new int[] {y, x});
                }
            //@ -
            }
        }
        //@ done
        List<int[]> both = new ArrayList<>();
        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                if (wet[0][r][c] && wet[1][r][c]) both.add(new int[] {r, c});
            }
        }
        return both;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int rows = next(), cols = next();
        int[][] h = new int[rows][cols];
        for (int[] row : h) {
            for (int c = 0; c < cols; c++) row[c] = next();
        }
        StringBuilder out = new StringBuilder();
        for (int[] cell : bothOceans(h)) {
            out.append(cell[0]).append(" ").append(cell[1]).append("\n");
        }
        System.out.print(out);
    //@ -
    }
}
