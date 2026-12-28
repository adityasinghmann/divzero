import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static int components(int n, int[][] edges) {
        //@ graph
        List<List<Integer>> ahead = new ArrayList<>(), back = new ArrayList<>();
        for (int i = 0; i <= n; i++) {
            ahead.add(new ArrayList<>());
            back.add(new ArrayList<>());
        }
        for (int[] edge : edges) {
            ahead.get(edge[0]).add(edge[1]);
            back.get(edge[1]).add(edge[0]);
        }
        boolean[] seen = new boolean[n + 1];
        List<Integer> finished = new ArrayList<>();
        //@ take
        for (int start = 1; start <= n; start++) {
            Deque<Integer> waiting = new ArrayDeque<>();
            waiting.push(start);
            while (!waiting.isEmpty()) {
                int v = waiting.pop();
                //@ leave
                if (v < 0) {
                    finished.add(-v);
                //@ enter
                } else if (!seen[v]) {
                    seen[v] = true;
                    waiting.push(-v);
                    for (int w : ahead.get(v)) {
                        if (!seen[w]) waiting.push(w);
                    }
                }
            //@ -
            }
        }
        //@ again
        int[] group = new int[n + 1];
        int groups = 0;
        for (int i = n - 1; i >= 0; i--) {
            if (group[finished.get(i)] != 0) continue;
            //@ new
            group[finished.get(i)] = ++groups;
            Deque<Integer> waiting = new ArrayDeque<>();
            waiting.push(finished.get(i));
            //@ flood
            while (!waiting.isEmpty()) {
                for (int w : back.get(waiting.pop())) {
                    if (group[w] != 0) continue;
                    group[w] = groups;
                    waiting.push(w);
                }
            }
        //@ -
        }
        //@ done
        return groups;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int n = next(), m = next();
        int[][] edges = new int[m][2];
        for (int i = 0; i < m; i++) {
            edges[i][0] = next();
            edges[i][1] = next();
        }
        System.out.println(components(n, edges));
    //@ -
    }
}
