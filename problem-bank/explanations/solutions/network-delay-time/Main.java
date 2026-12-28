import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static int lastArrival(int n, int[][] edges, int start) {
        //@ graph
        List<List<int[]>> arrows = new ArrayList<>();
        for (int i = 0; i <= n; i++) arrows.add(new ArrayList<>());
        for (int[] edge : edges) arrows.get(edge[0]).add(edge);
        //@ start
        int[] best = new int[n + 1];
        Arrays.fill(best, Integer.MAX_VALUE);
        PriorityQueue<int[]> waiting = new PriorityQueue<>((a, b) -> a[0] - b[0]);
        best[start] = 0;
        waiting.add(new int[] {0, start});
        //@ take
        while (!waiting.isEmpty()) {
            int[] entry = waiting.remove();
            int now = entry[0], u = entry[1];
            //@ stale
            if (now > best[u]) continue;
            //@ relax
            for (int[] edge : arrows.get(u)) {
                int v = edge[1], w = edge[2];
                if (now + w < best[v]) {
                    best[v] = now + w;
                    waiting.add(new int[] {best[v], v});
                }
            }
        //@ -
        }
        //@ done
        int last = 0;
        for (int node = 1; node <= n; node++) last = Math.max(last, best[node]);
        return last == Integer.MAX_VALUE ? -1 : last;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int n = next(), m = next();
        int[][] edges = new int[m][3];
        for (int[] edge : edges) {
            for (int k = 0; k < 3; k++) edge[k] = next();
        }
        System.out.println(lastArrival(n, edges, next()));
    //@ -
    }
}
