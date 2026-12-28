import java.io.*;
import java.util.*;

public class Main {
    static int shortestTour(int[][] cost) {
        //@ table
        final int NONE = 1000000000;
        int n = cost.length, all = (1 << n) - 1;
        int[][] best = new int[all + 1][n];
        for (int[] row : best) Arrays.fill(row, NONE);
        best[1][0] = 0;
        //@ states
        for (int seen = 1; seen <= all; seen += 2) {
            for (int last = 0; last < n; last++) {
                if (best[seen][last] == NONE) continue;
                //@ go
                for (int next = 1; next < n; next++) {
                    if ((seen >> next & 1) == 1) continue;
                    int total = best[seen][last] + cost[last][next];
                    int more = seen | 1 << next;
                    best[more][next] = Math.min(best[more][next], total);
                }
            //@ -
            }
        }
        //@ home
        int answer = NONE;
        for (int last = 1; last < n; last++) {
            answer = Math.min(answer, best[all][last] + cost[last][0]);
        }
        return answer;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int n = Integer.parseInt(tokens.nextToken());
        int[][] cost = new int[n][n];
        for (int[] row : cost) {
            tokens = new StringTokenizer(in.readLine());
            for (int c = 0; c < n; c++) {
                row[c] = Integer.parseInt(tokens.nextToken());
            }
        }
        System.out.println(shortestTour(cost));
    //@ -
    }
}
