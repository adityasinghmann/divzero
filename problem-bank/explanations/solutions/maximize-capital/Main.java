import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static long richest(int k, long w, int[][] projects) {
        //@ start
        Arrays.sort(projects, (a, b) -> Integer.compare(a[0], b[0]));
        PriorityQueue<Integer> profits = new PriorityQueue<>(Comparator.reverseOrder());
        int next = 0;
        for (int round = 0; round < k; round++) {
            //@ unlock
            while (next < projects.length && projects[next][0] <= w) {
                profits.add(projects[next][1]);
                next++;
            }
            //@ stuck
            if (profits.isEmpty()) break;
            //@ best
            w += profits.poll();
        //@ -
        }
        //@ done
        return w;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int k = next();
        long w = next();
        int[][] projects = new int[next()][2];
        for (int[] p : projects) {
            p[0] = next();
            p[1] = next();
        }
        System.out.println(richest(k, w, projects));
    //@ -
    }
}
