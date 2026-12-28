import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    //@ find
    static int find(int[] parent, int x) {
        while (parent[x] != x) {
            parent[x] = parent[parent[x]];
            x = parent[x];
        }
        return x;
    }
    //@ -

    static int[] extraEdge(int[][] edges) {
        //@ start
        int[] parent = new int[edges.length + 1];
        for (int point = 0; point < parent.length; point++) parent[point] = point;
        //@ take
        for (int[] edge : edges) {
            int a = find(parent, edge[0]), b = find(parent, edge[1]);
            //@ same
            if (a == b) return edge;
            //@ join
            parent[a] = b;
        //@ -
        }
        //@ never
        return new int[2];
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int m = next();
        int[][] edges = new int[m][2];
        for (int i = 0; i < m; i++) {
            edges[i][0] = next();
            edges[i][1] = next();
        }
        int[] extra = extraEdge(edges);
        System.out.println(extra[0] + " " + extra[1]);
    //@ -
    }
}
