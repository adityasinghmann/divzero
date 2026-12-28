import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static List<int[]> critical(int n, int[][] cables) {
        //@ graph
        List<List<Integer>> linked = new ArrayList<>();
        for (int i = 0; i <= n; i++) linked.add(new ArrayList<>());
        for (int[] cable : cables) {
            linked.get(cable[0]).add(cable[1]);
            linked.get(cable[1]).add(cable[0]);
        }
        int[] number = new int[n + 1], from = new int[n + 1];
        List<Integer> order = new ArrayList<>();
        Deque<int[]> waiting = new ArrayDeque<>();
        waiting.push(new int[] {1, 0});
        //@ take
        while (!waiting.isEmpty()) {
            int[] entry = waiting.pop();
            int v = entry[0];
            if (number[v] != 0) continue;
            //@ enter
            order.add(v);
            number[v] = order.size();
            from[v] = entry[1];
            for (int w : linked.get(v)) {
                if (number[w] == 0) waiting.push(new int[] {w, v});
            }
        //@ -
        }
        //@ back
        int[] low = number.clone();
        List<int[]> found = new ArrayList<>();
        for (int i = n - 1; i > 0; i--) {
            int v = order.get(i);
            for (int w : linked.get(v)) {
                if (w != from[v]) low[v] = Math.min(low[v], low[w]);
            }
            //@ decide
            if (low[v] == number[v]) {
                found.add(new int[] {Math.min(v, from[v]), Math.max(v, from[v])});
            }
        //@ -
        }
        //@ done
        found.sort((a, b) -> a[0] != b[0] ? a[0] - b[0] : a[1] - b[1]);
        return found;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int n = next(), m = next();
        int[][] cables = new int[m][2];
        for (int i = 0; i < m; i++) {
            cables[i][0] = next();
            cables[i][1] = next();
        }
        StringBuilder out = new StringBuilder();
        for (int[] c : critical(n, cables)) out.append(c[0] + " " + c[1] + "\n");
        System.out.print(out.length() == 0 ? "EMPTY\n" : out);
    //@ -
    }
}
