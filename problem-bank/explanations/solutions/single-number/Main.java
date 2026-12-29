import java.io.*;
import java.util.*;

public class Main {
    static int single(int[] nums) {
        //@ start
        int all = 0;
        //@ flip
        for (int x : nums) all ^= x;
        //@ done
        return all;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        System.out.println(single(nums));
    //@ -
    }
}
