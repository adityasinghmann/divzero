import java.io.*;
import java.util.*;

public class Main {
    static long gcd(long a, long b) {
        while (b != 0) {
            //@ divide
            long rest = a % b;
            a = b;
            b = rest;
        //@ -
        }
        //@ found
        return a;
    //@ -
    }

    static long[] gcdAndLcm(int[] nums) {
        //@ start
        long divisor = nums[0], multiple = nums[0];
        for (int x : nums) {
            //@ divisor
            divisor = gcd(divisor, x);
            //@ multiple
            multiple = multiple / gcd(multiple, x) * x;
        //@ -
        }
        //@ done
        return new long[]{divisor, multiple};
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        long[] both = gcdAndLcm(nums);
        System.out.println(both[0] + " " + both[1]);
    //@ -
    }
}
