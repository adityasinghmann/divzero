import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static int[] meet(int[] parent, int[][] queries) {
        //@ depth
        int n = parent.length;
        int[] depth = new int[n], out = new int[queries.length];
        for (int x = 1; x < n; x++) depth[x] = depth[parent[x]] + 1;
        //@ double
        List<int[]> up = new ArrayList<>(List.of(parent));
        while ((1 << up.size()) < n) {
            int[] half = up.get(up.size() - 1);
            int[] next = new int[n];
            for (int x = 0; x < n; x++) next[x] = half[half[x]];
            up.add(next);
        }
        for (int q = 0; q < queries.length; q++) {
            int a = queries[q][0], b = queries[q][1];
            //@ deeper
            if (depth[a] < depth[b]) {
                int other = a;
                a = b;
                b = other;
            }
            //@ level
            int gap = depth[a] - depth[b];
            for (int k = 0; k < up.size(); k++) {
                if ((gap >> k & 1) == 1) a = up.get(k)[a];
            }
            //@ jump
            for (int k = up.size() - 1; k >= 0; k--) {
                if (up.get(k)[a] != up.get(k)[b]) {
                    a = up.get(k)[a];
                    b = up.get(k)[b];
                }
            }
            //@ answer
            out[q] = a == b ? a : parent[a];
        //@ -
        }
        //@ done
        return out;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int n = next();
        int[] parent = new int[n + 1];  // the root is its own parent
        for (int i = 1; i <= n; i++) parent[i] = next();
        int[][] queries = new int[next()][2];
        for (int[] q : queries) {
            q[0] = next();
            q[1] = next();
        }
        StringBuilder out = new StringBuilder();
        for (int answer : meet(parent, queries)) out.append(answer).append("\n");
        System.out.print(out);
    //@ -
    }
}
