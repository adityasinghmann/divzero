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

    static int countProvinces(int[][] linked) {
        //@ start
        int n = linked.length, groups = n;
        int[] parent = new int[n];
        for (int city = 0; city < n; city++) parent[city] = city;
        //@ look
        for (int i = 0; i < n; i++) {
            for (int j = 0; j < i; j++) {
                if (linked[i][j] == 0) continue;
                //@ join
                int a = find(parent, i), b = find(parent, j);
                if (a != b) {
                    parent[a] = b;
                    groups--;
                }
            //@ -
            }
        }
        //@ done
        return groups;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int rows = next(), cols = next();
        int[][] linked = new int[rows][cols];
        for (int[] row : linked) {
            for (int c = 0; c < cols; c++) row[c] = next();
        }
        System.out.println(countProvinces(linked));
    //@ -
    }
}
