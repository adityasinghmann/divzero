import java.io.*;
import java.util.*;

public class Main {
    static final long MOD = 1_000_000_007, BASE = 31;

    static boolean repeated(String s, int size) {
        //@ first
        long hash = 0, top = 1;
        for (char c : s.substring(0, size).toCharArray()) {
            hash = (hash * BASE + c - 'a' + 1) % MOD;
        }
        for (int i = 1; i < size; i++) top = top * BASE % MOD;
        Map<Long, List<Integer>> seen = new HashMap<>();
        seen.computeIfAbsent(hash, h -> new ArrayList<>()).add(0);
        for (int i = 1; i + size <= s.length(); i++) {
            //@ roll
            hash = (hash + MOD - (s.charAt(i - 1) - 'a' + 1) * top % MOD) % MOD;
            hash = (hash * BASE + s.charAt(i + size - 1) - 'a' + 1) % MOD;
            //@ compare
            for (int j : seen.getOrDefault(hash, List.of())) {
                if (s.regionMatches(i, s, j, size)) return true;
            }
            //@ remember
            seen.computeIfAbsent(hash, h -> new ArrayList<>()).add(i);
        //@ -
        }
        //@ nothing
        return false;
    //@ -
    }

    static int longest(String s) {
        //@ start
        int low = 0, high = s.length();
        while (high - low > 1) {
            //@ middle
            int mid = (low + high) / 2;
            //@ shift
            if (repeated(s, mid)) low = mid;
            else high = mid;
        //@ -
        }
        //@ done
        return low;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        System.out.println(longest(in.readLine().trim()));
    //@ -
    }
}
