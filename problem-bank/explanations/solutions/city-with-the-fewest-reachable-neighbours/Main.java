import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static int quietest(int n, int[][] roads, int limit) {
        //@ start
        int[][] dist = new int[n + 1][n + 1];
        for (int[] row : dist) Arrays.fill(row, 1_000_000_000);
        for (int city = 1; city <= n; city++) dist[city][city] = 0;
        for (int[] road : roads) {
            dist[road[0]][road[1]] = dist[road[1]][road[0]] = road[2];
        }
        //@ middle
        for (int k = 1; k <= n; k++) {
            //@ shorter
            for (int i = 1; i <= n; i++) {
                for (int j = 1; j <= n; j++) {
                    dist[i][j] = Math.min(dist[i][j], dist[i][k] + dist[k][j]);
                }
            }
        //@ -
        }
        //@ count
        int best = 0, fewest = n;
        for (int city = 1; city <= n; city++) {
            int near = -1;
            for (int j = 1; j <= n; j++) {
                if (dist[city][j] <= limit) near++;
            }
            if (near <= fewest) {
                best = city;
                fewest = near;
            }
        }
        //@ done
        return best;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int n = next(), m = next();
        int[][] roads = new int[m][3];
        for (int[] edge : roads) {
            for (int k = 0; k < 3; k++) edge[k] = next();
        }
        System.out.println(quietest(n, roads, next()));
    //@ -
    }
}
