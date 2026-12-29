import java.io.*;
import java.util.*;

public class Main {
    static int longest(String s) {
        //@ start
        Map<Character, Integer> last = new HashMap<>();
        int left = 0, best = 0;
        for (int right = 0; right < s.length(); right++) {
            //@ jump
            int seen = last.getOrDefault(s.charAt(right), -1);
            if (seen >= left) left = seen + 1;
            //@ enter
            last.put(s.charAt(right), right);
            best = Math.max(best, right - left + 1);
        //@ -
        }
        //@ done
        return best;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        System.out.println(longest(in.readLine().trim()));
    //@ -
    }
}
