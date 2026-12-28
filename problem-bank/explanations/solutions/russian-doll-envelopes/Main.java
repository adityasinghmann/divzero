import java.io.*;
import java.util.*;

public class Main {
    static int nested(int[][] envelopes) {
        //@ sort
        Arrays.sort(envelopes, (a, b) -> a[0] != b[0] ? a[0] - b[0] : b[1] - a[1]);
        //@ start
        int[] tails = new int[envelopes.length];
        int size = 0;
        //@ loop
        for (int[] envelope : envelopes) {
            int h = envelope[1];
            //@ find
            int spot = Arrays.binarySearch(tails, 0, size, h);
            if (spot < 0) spot = -(spot + 1);
            //@ extend
            if (spot == size) {
                tails[size++] = h;
            //@ improve
            } else {
                tails[spot] = h;
            }
        //@ -
        }
        //@ done
        return size;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        int[][] envelopes = new int[n][2];
        for (int[] e : envelopes) {
            StringTokenizer tokens = new StringTokenizer(in.readLine());
            e[0] = Integer.parseInt(tokens.nextToken());
            e[1] = Integer.parseInt(tokens.nextToken());
        }
        System.out.println(nested(envelopes));
    //@ -
    }
}
