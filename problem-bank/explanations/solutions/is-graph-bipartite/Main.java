import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static boolean twoGroups(int n, int[][] edges) {
        //@ graph
        List<List<Integer>> linked = new ArrayList<>();
        for (int i = 0; i <= n; i++) linked.add(new ArrayList<>());
        for (int[] edge : edges) {
            linked.get(edge[0]).add(edge[1]);
            linked.get(edge[1]).add(edge[0]);
        }
        int[] group = new int[n + 1];
        Queue<Integer> waiting = new ArrayDeque<>();
        //@ begin
        for (int start = 1; start <= n; start++) {
            if (group[start] != 0) continue;
            group[start] = 1;
            waiting.add(start);
            //@ take
            while (!waiting.isEmpty()) {
                int u = waiting.remove();
                //@ look
                for (int v : linked.get(u)) {
                    if (group[v] == group[u]) return false;
                    if (group[v] == 0) {
                        group[v] = 3 - group[u];
                        waiting.add(v);
                    }
                }
            //@ -
            }
        }
        //@ done
        return true;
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
        System.out.println(twoGroups(n, edges));
    //@ -
    }
}
